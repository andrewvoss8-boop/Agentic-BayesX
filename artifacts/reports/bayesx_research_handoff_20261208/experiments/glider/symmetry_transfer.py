"""Sealed prospective node 4 and retrospective node 23 with one fixed likelihood change."""
import argparse
import json
from pathlib import Path
import numpy as np
from scipy.special import ndtr
from scipy.optimize import brentq
from external import FREQ,ROOT,external_curves,geometry,point_row,load_modes,peak_features,db,dump,digest,group_median,quantile
PROTOCOL='62ff820722a78b6adbbb16f73a83d2f5159601d424f35af64873ba845ecebb25'
ZERO={(28,'-Y'),(29,'-Y'),(31,'-Y')}

def params_for(resid,grid,arm,hold,drives,omit):
    sites=np.array([d[0] for d in drives])
    gains=np.arange(-18,19)
    sse=np.zeros((len(grid),len(gains)))
    for site in np.unique(sites[sites!=hold]):
        pairs=[(i,j) for i in range(arm) for j,d in enumerate(drives)
               if d[0]==site and not (omit and i==0 and d in ZERO)]
        if not pairs:continue
        r=np.stack([resid[:,i,j,:] for i,j in pairs],axis=1)
        sse+=(r**2).mean(axis=1).sum(axis=-1)[:,None]+2*r.mean(axis=1).sum(axis=-1)[:,None]*gains+3*gains**2
    k,ig=np.unravel_index(np.argmin(sse),sse.shape)
    sf,z=grid.T
    lp=-.5*((np.log(sf)/.04)**2+(np.log(z/.02)/.65)**2)
    lp=lp[:,None]-.5*(gains/3)**2-sse/(2*6**2)
    wg=1/sf; wg[np.isclose(sf,.9)|np.isclose(sf,1.1)]*=.5;wg[np.isclose(z,.005)|np.isclose(z,.06)]*=.5
    gg=np.ones(len(gains));gg[[0,-1]]=.5
    weight=np.exp(lp-lp.max())*wg[:,None]*gg;weight/=weight.sum()
    return k,ig,gains,weight.ravel()

def predict(src):
    assert digest(ROOT/'symmetry-protocol.md')==PROTOCOL
    sensors=[2,20];targets=[23,4]
    curves=external_curves(src,set(sensors))
    drives=sorted({d for n,d in curves});sites=np.array([d[0] for d in drives])
    g,_,_,_,sh,om=load_modes(src);coords=geometry(src/'Diana2_REF_acc.unv')
    out=np.stack([point_row((n,'+Z'),coords,g,sh)[0] for n in sensors+targets])
    inp=np.stack([point_row(d,coords,g,sh)[0] for d in drives])
    prod=(out[:,None,:]*inp).reshape(-1,len(om))
    obs=db(peak_features(np.array([[curves[n,d] for d in drives] for n in sensors]).transpose(2,0,1)))
    w=2*np.pi*FREQ[:,None]
    def simulate(s,z):
        pole=s*om
        h=-w**2/(pole**2-w**2+2j*z*w*pole)
        val=(h@prod.T).reshape(len(FREQ),4,len(drives))
        return db(peak_features(val[:,:2,:]))-obs,db(np.max(np.abs(val[:,2:,:]),axis=0))
    grid=np.array([(s,z) for s in np.linspace(.9,1.1,21) for z in np.geomspace(.005,.06,11)])
    residual,pk=map(np.stack,zip(*(simulate(s,z) for s,z in grid)))
    nominal=simulate(1,.02)[1]
    frozen=json.loads((ROOT/'external-predictions.json').read_text())
    assert {tuple(f['sensors']) for f in frozen['fits']}=={(2,),(2,20)}
    previous={(p['site'],p['direction'],p['arm']):p for p in frozen['predictions_db_re_1_ms2_per_N']}
    rows=[];fits=[]
    for hold in sorted(set(sites)):
        for arm,n in [('base',1),('extra',2)]:
            for changed in [False,True]:
                k,ig,gains,wt=params_for(residual,grid,n,hold,drives,changed)
                fits.append(dict(site=int(hold),arm=arm,changed=changed,gain_db=int(gains[ig]),freq=float(grid[k,0]),damping=float(grid[k,1])))
                for j in np.flatnonzero(sites==hold):
                    for m,node in enumerate(targets):
                        x=(pk[:,m,j,None]+gains).ravel()
                        def cdf(y):return np.dot(wt,ndtr((y-x)/6))
                        lo,hi=[float(brentq(lambda y:cdf(y)-p,x.min()-60,x.max()+60)) for p in (.05,.95)]
                        row=dict(arm=arm,changed=changed,site=int(hold),direction=drives[j][1],target=node,
                            nominal=float(nominal[m,j]),deterministic=float(pk[k,m,j]+gains[ig]),bayesian=quantile(x,wt,.5),lower90=lo,upper90=hi)
                        if node==23 and not changed:
                            prev=previous[int(hold),drives[j][1],arm]
                            for key in ['nominal','deterministic','bayesian','lower90','upper90']:
                                assert np.isclose(row[key],prev[key],atol=1e-7), (row[key],prev[key])
                        rows.append(row)
    out_file=ROOT/'symmetry-predictions.json'
    dump(out_file,{'protocol_sha256':PROTOCOL,'script_sha256':digest(Path(__file__)),'source_sha256':digest(src/'ref_selected.unv'),
         'fits':fits,'predictions_db_re_1_ms2_per_N':rows})
    print('Sealed',digest(out_file),len(rows),'rows')
def score(src,locked):
    assert digest(ROOT/'symmetry-predictions.json')==locked
    pred=json.loads((ROOT/'symmetry-predictions.json').read_text())
    assert digest(Path(__file__))==pred['script_sha256'] and digest(src/'ref_selected.unv')==pred['source_sha256']
    assert digest(ROOT/'symmetry-protocol.md')==pred['protocol_sha256']
    c=external_curves(src,{23,4});rr=pred['predictions_db_re_1_ms2_per_N']
    assert len(c)==30
    for r in rr:
        obs=float(np.abs(c[r['target'],(r['site'],r['direction'])]).max())
        r['actual_peak_ms2_per_N']=obs;r['actual_db']=float(db(obs))
    summary=[]
    for target in [23,4]:
        for arm in ['base','extra']:
            for changed in [False,True]:
                rows=[r for r in rr if (r['target'],r['arm'],r['changed'])==(target,arm,changed)]
                sites=np.array([r['site'] for r in rows])
                res={m:group_median(np.abs([r[m]-r['actual_db'] for r in rows]),sites)
                     for m in ['nominal','deterministic','bayesian']}
                worst=max(rows,key=lambda r:r['actual_db']-r['upper90'])
                zero=np.array([(r['site'],r['direction']) in ZERO for r in rows])
                err=np.array([abs(r['bayesian']-r['actual_db']) for r in rows])
                cov=sum(r['lower90']<=r['actual_db']<=r['upper90'] for r in rows)
                summary.append(dict(target=target,arm=arm,changed=changed,site_median_abs_error_db=res,covered90=cov,
                      upper_exceedances=sum(r['actual_db']>r['upper90'] for r in rows),
                      worst_actual_over_upper_db=worst['actual_db']-worst['upper90'],worst_upper_drive=[worst['site'],worst['direction']],
                      median_upper_over_actual_db=group_median(np.array([r['upper90']-r['actual_db'] for r in rows]),sites),
                      median_direction_error_symmetry_db=float(np.median(err[zero])),median_direction_error_other_db=float(np.median(err[~zero]))))
    dump(ROOT/'symmetry-scores.json',{'sealed_sha256':locked,'summary':summary,'rows':rr})
    for s in summary:
        print(s['target'],s['arm'],s['changed'],[round(x,2) for x in s['site_median_abs_error_db'].values()],
              s['covered90'],s['upper_exceedances'],round(s['worst_actual_over_upper_db'],2),
              round(s['median_direction_error_symmetry_db'],2),round(s['median_direction_error_other_db'],2))
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('action',choices=['predict','score']);ap.add_argument('source',type=Path);ap.add_argument('--sealed-hash')
    a=ap.parse_args();predict(a.source) if a.action=='predict' else score(a.source,a.sealed_hash)
