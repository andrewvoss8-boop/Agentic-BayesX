"""Conditional prediction of upper-structure NASA FEM/test magnitude discrepancies."""
import csv
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.spatial.distance import cdist, pdist
from scipy.stats import t

here = Path(__file__).resolve().parent
with (here.parent.parent / 'tier4-result/survey-locations.csv').open() as f:
    locations = list(csv.DictReader(f))
with np.load(here/'signed-residuals.npz') as data:
    curves = {k:v for k,v in data.items()}
xyz, group, available = {}, {}, defaultdict(set)
bands = np.arange(50, 250, 50)
residuals, samples = {}, {}
for row in locations:
    site = int(row['node'])
    d, axis = row['drive'], row['axis']
    xyz[site] = np.array([float(row[k]) for k in ('x_in','y_in','z_in')])
    group[site] = int(row['group'])
    available[site].add((d,axis))
    freq, delta = curves[f'{d}_{site}_{axis}']
    for lo in bands:
        vals = delta[(freq >= lo) & (freq < lo+50)]
        assert len(vals)>0
        key = site,d,axis,int(lo)
        samples[key]=vals
        residuals[key]=float(np.median(vals))

def dist(a, b):
    return cdist([xyz[i] for i in a], [xyz[i] for i in b])

upper = sorted(i for i in xyz if group[i] <= 7)
lower_refs = sorted(i for i in xyz if group[i] > 7 and len(available[i]) == 6)
upper_refs = sorted(i for i in upper if len(available[i]) == 6)
centroid = np.mean([xyz[i] for i in lower_refs], axis=0)
base = [min(lower_refs, key=lambda i:(np.linalg.norm(xyz[i]-centroid),i))]
while len(base)<3:
    base.append(min(set(lower_refs)-set(base), key=lambda i:(-np.min(dist([i],base)),i)))
def extra(pool):
    return min(set(pool)-set(base),key=lambda i:(np.mean(dist(upper,base+[i]).min(axis=1)),i))
plus_lower, plus_upper = extra(lower_refs),extra(upper_refs)
targets = sorted(set(upper)-{plus_upper})
length = np.median(pdist(np.array([xyz[i] for i in lower_refs])))
def kernel(a,b):
    return 1 + np.exp(-dist(a,b)/length)

layouts = {'three_lower':base,'four_lower':base+[plus_lower],'three_lower_one_upper':base+[plus_upper]}
out=[]
for name,refs in layouts.items():
    kn = kernel(refs,refs)+np.eye(len(refs))
    cross = kernel(targets,refs)
    weights = np.linalg.solve(kn,cross.T).T
    variance = 3-np.sum(weights*cross,axis=1)
    for idx,site in enumerate(targets):
        for d,axis in sorted(available[site]):
            for lo in bands:
                key = site,d,axis,int(lo)
                y=np.array([residuals[i,d,axis,int(lo)] for i in refs])
                scale2=y@np.linalg.solve(kn,y)/len(refs)
                half=t.ppf(.975,len(refs))*np.sqrt(variance[idx]*scale2)
                truth=residuals[key]
                for method,pred in [('nominal',0.),('median_offset',np.median(y)),('conditioned_field',weights[idx]@y)]:
                    out.append(dict(layout=name,method=method,site=site,drive=d,axis=axis,band_lo=int(lo),
                                    true_band_db=truth,predicted_db=pred,band_error_db=abs(truth-pred),
                                    curve_error_db=np.median(np.abs(samples[key]-pred)),
                                    width95_db=2*half if method=='conditioned_field' else '',
                                    covered95=int(abs(truth-pred)<=half) if method=='conditioned_field' else ''))
with (here/'predictions.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)

def site_values(rows,metric):
    groups=defaultdict(list)
    for r in rows:
        groups[r['site']].append(r[metric])
    return {i:float(np.median(v)) for i,v in groups.items()}

summary={}
site_errors={}
for layout in layouts:
    for method in ['nominal','median_offset','conditioned_field']:
        for drive in ['all','11101X','11110Y']:
            rr=[r for r in out if r['layout']==layout and r['method']==method and (drive=='all' or r['drive']==drive)]
            band=site_values(rr,'band_error_db')
            point=site_values(rr,'curve_error_db')
            k=f'{layout}/{method}/{drive}'
            summary[k]={'sites':len(band),'band_MAE_site_median_db':np.median(list(band.values())),
                    'curve_MAE_site_median_db':np.median(list(point.values())),
                    'worst_site_band_median_error_db':max(band.values())}
            if method=='conditioned_field':
                # Equal site weighting for coverage; each site contributes its fraction of covered observations.
                cov=defaultdict(list)
                for r in rr:cov[r['site']].append(r['covered95'])
                summary[k].update(coverage95_equal_site=float(np.mean([np.mean(v) for v in cov.values()])),
                                  width95_site_median_db=np.median(list(site_values(rr,'width95_db').values())))
            if drive=='all':site_errors[layout,method]=band
comp={}
for a,b in [(('three_lower_one_upper','conditioned_field'),('four_lower','conditioned_field')),
            (('three_lower_one_upper','conditioned_field'),('three_lower_one_upper','median_offset')),
            (('three_lower_one_upper','conditioned_field'),('three_lower_one_upper','nominal'))]:
    diff=np.array([site_errors[a][i]-site_errors[b][i] for i in targets])
    comp['/'.join(a)+' minus '+'/'.join(b)]={'median_paired_difference_db':np.median(diff),
            'sites_improved':int(np.sum(diff<0)),'sites_tied':int(np.sum(diff==0)),'total':len(targets)}
result={'layouts':layouts,'upper_target_count':len(targets),'length_inches':length,
        'site_summaries':summary,'paired':comp}
(here/'results.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in summary.items() if k.endswith('/all')},indent=1))
print(comp)
