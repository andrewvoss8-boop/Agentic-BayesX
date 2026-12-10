"""Independent control using only force-calibrated external reference accelerometers."""
from collections import defaultdict
from itertools import islice
from pathlib import Path
import argparse
import json
import numpy as np
from scipy.optimize import brentq
from scipy.special import ndtr

from model import BANDS,db,geometry,load_modes,point_row
from observations import channel
from run import ROOT,digest,dump,estimate,group_median,quantile,select_sensor

PROTOCOL='fecd8ab1580697bc80c273738e7f6330a3a9db265b4f2758ed929dab31df6c5c'
BASE=2
WINGS=[6,8,10,12,14,16,18,20]
TARGET=23
FREQ=np.arange(20,201)*.25

def external_curves(src,nodes):
    records=defaultdict(list)
    with (src/'ref_selected.unv').open() as f:
        for line in f:
            if line.strip()!='58':continue
            h=[l.strip() for l in islice(f,11)]
            (node,axis),drive=map(channel,h[0].removeprefix('FRF for ').split('/'))
            if axis!='+Z' or node not in nodes:continue
            assert (h[8].split()[-1],h[9].split()[-1])==('g','N')
            assert h[6].split()[:3]==['5','1025','1'] and np.isclose(float(h[6].split()[4]),.25)
            rows=[]
            for l in f:
                if l.strip()=='-1':break
                rows.append(l)
            data=np.fromstring(' '.join(rows),sep=' ')
            assert 2050<=len(data)<=2055 and np.all(data[2050:]==0)
            trace=(data[:2050:2]+1j*data[1:2050:2])[20:201]*9.80665
            assert np.isfinite(trace).all()
            records[node,drive].append(trace)
    assert all(len(a)==(2 if d==(28,'-Y') else 1) for (n,d),a in records.items())
    return {key:np.mean(values,axis=0) for key,values in records.items()}

def peak_features(x):
    return np.stack([np.max(np.abs(x[(FREQ>=lo)&((FREQ<=hi) if i==2 else (FREQ<hi))]),axis=0)
                     for i,(lo,hi) in enumerate(BANDS)],axis=-1)

def predict(src):
    assert digest(ROOT/'external-protocol.md')==PROTOCOL
    sensors=[BASE,*WINGS]
    curves=external_curves(src,set(sensors))
    drives=sorted({d for n,d in curves})
    assert len(drives)==15 and len(curves)==len(sensors)*len(drives)
    sites=np.array([d[0] for d in drives])
    measured=np.array([[curves[n,d] for d in drives] for n in sensors])
    obs=db(peak_features(measured.transpose(2,0,1)))
    grid,_,_,_,shapes,omega=load_modes(src)
    coords=geometry(src/'Diana2_REF_acc.unv')
    response_rows=np.array([point_row((n,'+Z'),coords,grid,shapes)[0] for n in sensors+[TARGET]])
    inputs=np.array([point_row(d,coords,grid,shapes)[0] for d in drives])
    products=(response_rows[:,None,:]*inputs).reshape(-1,len(omega))
    def simulate(sf,z):
        w=2*np.pi*FREQ[:,None]; poles=omega*sf
        h=-w**2/(poles**2-w**2+2j*z*w*poles)
        values=(h@products.T).reshape(len(FREQ),len(sensors)+1,len(drives))
        return db(peak_features(values[:,:-1,:])),db(np.max(np.abs(values[:,-1,:]),axis=0))
    params=np.array([(sf,z) for sf in np.linspace(.9,1.1,21) for z in np.geomspace(.005,.06,11)])
    all_pred,targets=map(np.stack,zip(*(simulate(s,z) for s,z in params)))
    nominal=simulate(1.,.02)[1]
    output=[];fits=[]
    for hold in np.unique(sites):
        train=sites!=hold
        extra=select_sensor(measured,sites,train,0)
        for arm,used in [('base',[0]),('extra',[0,extra])]:
            (i,g),weights,gains=estimate(all_pred,obs,sites,train,used,params)
            flatw=weights.ravel()
            fits.append(dict(site=int(hold),arm=arm,sensors=[sensors[k] for k in used],
                        frequency_multiplier=float(params[i,0]),damping=float(params[i,1]),gain_db=float(gains[g])))
            for j in np.flatnonzero(~train):
                x=(targets[:,j,None]+gains).ravel()
                def cdf(y):return np.dot(flatw,ndtr((y-x)/6))
                lo,hi=[float(brentq(lambda y:cdf(y)-p,x.min()-60,x.max()+60)) for p in [.05,.95]]
                output.append(dict(site=int(hold),direction=drives[j][1],arm=arm,
                              nominal=float(nominal[j]),deterministic=float(targets[i,j]+gains[g]),
                              bayesian=quantile(x,flatw,.5),lower90=lo,upper90=hi))
    obj={'target':'external node 23 +Z, right elevator tip','protocol_sha256':PROTOCOL,'curves_sha256':digest(src/'ref_selected.unv'),
         'script_sha256':digest(Path(__file__)),'dependencies_sha256':{n:digest(ROOT/n) for n in ['model.py','run.py','observations.py']},
         'fits':fits,'predictions_db_re_1_ms2_per_N':output}
    dump(ROOT/'external-predictions.json',obj)
    print('EXTERNAL PREDICTIONS SEALED',digest(ROOT/'external-predictions.json'),len(output),'rows')

def score(src,locked):
    assert digest(ROOT/'external-predictions.json')==locked
    pred=json.loads((ROOT/'external-predictions.json').read_text())
    assert digest(ROOT/'external-protocol.md')==pred['protocol_sha256']
    assert digest(src/'ref_selected.unv')==pred['curves_sha256'] and digest(Path(__file__))==pred['script_sha256']
    assert all(digest(ROOT/n)==h for n,h in pred['dependencies_sha256'].items())
    data=external_curves(src,{TARGET})
    assert len(data)==15
    result=pred['predictions_db_re_1_ms2_per_N']
    for r in result:
        observed=float(np.abs(data[TARGET,(r['site'],r['direction'])]).max())
        r['observed_peak_ms2_per_N']=observed
        r['observed']=float(db(observed))
        r['covered90']=r['lower90']<=r['observed']<=r['upper90']
        for m in ('nominal','deterministic','bayesian'):r[m+'_peak_ms2_per_N']=10**(r[m]/20)
    summary={}
    for arm in ['base','extra']:
        rr=[r for r in result if r['arm']==arm];sites=np.array([r['site'] for r in rr]);ss={}
        for m in ('nominal','deterministic','bayesian'):
            e=np.array([r[m]-r['observed'] for r in rr])
            ss[m]={'site_median_abs_error_db':group_median(abs(e),sites),'site_median_bias_db':group_median(e,sites),
                   'direction_median_abs_error_db':float(np.median(abs(e)))}
        ss['covered_90']=sum(r['covered90'] for r in rr)
        ss['mean_site_coverage']=np.mean([np.mean([r['covered90'] for r in rr if r['site']==s]) for s in set(sites)])
        ss['median_width_db']=np.median([r['upper90']-r['lower90'] for r in rr]);summary[arm]=ss
    dump(ROOT/'external-scores.json',{'sealed_predictions_sha256':locked,'summary':summary,'rows':result})
    print(json.dumps(summary,indent=1))

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('action',choices=['predict','score']);ap.add_argument('source',type=Path)
    ap.add_argument('--sealed-hash');a=ap.parse_args()
    if a.action=='predict':predict(a.source)
    else:score(a.source,a.sealed_hash)
