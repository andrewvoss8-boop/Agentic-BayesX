"""Run 'predict' before 'score'. Inputs are the unmodified CC BY 4.0 public files."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from scipy.special import ndtr
from scipy.optimize import brentq
from model import geometry,load_modes,point_row,bending_row,frequency_responses,peaks,db
from observations import read_curves

ROOT=Path(__file__).resolve().parent
PROTOCOL='9915323a5af5ebcff41957f67b08dcb925a890b0080b7ef104e80f012b256849'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(path,obj):path.write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')

def group_median(y,sites):
    return float(np.median([np.median(y[sites==g]) for g in np.unique(sites)]))

def select_sensor(measured,sites,train,basenum):
    ref=measured[basenum,train]
    energy=np.sum(np.abs(ref)**2,axis=-1)
    assert (energy>0).all()
    ranked=[]
    for idx,obs in enumerate(measured):
        if idx==basenum:continue
        candidate=obs[train]
        coef=np.sum(np.conj(ref)*candidate,axis=-1)/energy
        rms=np.sqrt(np.mean(np.abs(candidate-coef[:,None]*ref)**2,axis=-1))
        ranked.append((group_median(rms,sites[train]),-idx))
    return -max(ranked)[1]

def quantile(x,w,p):
    order=np.argsort(x)
    return float(x[order][np.searchsorted(np.cumsum(w[order]),p)])

def estimate(pred,obs,sites,train,used,params):
    # Squared residual for each k,z vector is quadratic in the dB gain.
    r=pred[:,used,:,:]-obs[None,used,:,:]
    m=[];s=[]
    for site in np.unique(sites[train]):
        sub=r[:,:,sites==site,:]
        m.append(sub.mean(axis=(1,2)).sum(axis=1))
        s.append((sub**2).mean(axis=(1,2)).sum(axis=1))
    gain=np.arange(-18.,19)
    sse=np.sum(s,axis=0)[:,None]+2*np.sum(m,axis=0)[:,None]*gain+len(m)*3*gain**2
    fitted=np.unravel_index(np.argmin(sse),sse.shape)
    sf,z=params.T
    lp=-0.5*((np.log(sf)/.04)**2+(np.log(z/.02)/.65)**2)
    lp=lp[:,None]-0.5*(gain/3)**2-sse/(2*6**2)
    # Finite grid quadrature in log frequency multiplier, log damping and gain.
    weights=1/sf
    weights[np.isclose(sf,.90)|np.isclose(sf,1.10)]*=.5
    weights[np.isclose(z,.005)|np.isclose(z,.06)]*=.5
    wg=np.ones(gain.size);wg[[0,-1]]=.5
    w=np.exp(lp-lp.max())*weights[:,None]*wg[None,:]
    w/=w.sum()
    return fitted,w,gain

def run_prediction(src):
    assert digest(ROOT/'protocol.md')==PROTOCOL
    motion=read_curves(src/'Clean_FRF_ROS.unv')
    sensors=sorted({s for s,d in motion})
    drives=sorted({d for s,d in motion})
    assert len(sensors)==12 and len(drives)==15 and len(motion)==len(sensors)*len(drives)
    base=sensors.index((2,'+Z'))
    sites=np.array([d[0] for d in drives])
    measured=np.array([[motion[s,d] for d in drives] for s in sensors])
    obs=db(peaks(measured.transpose(2,0,1)))
    grid,bars,props,modulus,shapes,omega=load_modes(src)
    response_coords=geometry(src/'Clean_FRF_ROS.unv')
    drive_coords=geometry(src/'Diana2_REF_acc.unv')
    motion_rows,response_map=zip(*[point_row(s,response_coords,grid,shapes) for s in sensors])
    inputs,drive_map=zip(*[point_row(d,drive_coords,grid,shapes) for d in drives])
    products=(np.asarray(motion_rows)[:,None,:]*inputs).reshape(-1,len(omega))
    bend,bend_meta=bending_row(grid,bars,props,modulus,shapes)
    bend_products=bend*inputs
    def model(s,z):
        fr=frequency_responses(s,z,omega,products)
        return db(peaks(fr).reshape(len(sensors),len(drives),3))
    def wing(s,z):
        return db(np.abs(frequency_responses(s,z,omega,bend_products,target=True)).max(axis=0))
    params=np.array([(s,z) for s in np.linspace(.9,1.1,21) for z in np.geomspace(.005,.06,11)])
    pred=np.array([model(s,z) for s,z in params])
    wing_grid=np.array([wing(s,z) for s,z in params])
    raw=wing(1,.02)
    rows=[];fits=[]
    for held in np.unique(sites):
        train=sites!=held
        extra=select_sensor(measured,sites,train,base)
        for name,used in [('base',[base]),('extra',[base,extra])]:
            (ip,ig),w,gain=estimate(pred,obs,sites,train,used,params)
            flat_w=w.ravel()
            fits.append(dict(site=int(held),arm=name,motion_nodes=[sensors[i][0] for i in used],
                             fitted_frequency_factor=float(params[ip,0]),fitted_damping_ratio=float(params[ip,1]),
                             fitted_gain_db=float(gain[ig]),posterior_mean_gain_db=float(np.sum(w*gain))))
            for j in np.flatnonzero(~train):
                x=(wing_grid[:,j,None]+gain).ravel()
                def prob(y):return np.dot(flat_w,ndtr((y-x)/6.))
                lo,hi=[float(brentq(lambda y:prob(y)-p,x.min()-60,x.max()+60)) for p in [.05,.95]]
                rows.append(dict(site=int(held),direction=drives[j][1],arm=name,
                            nominal=float(raw[j]),deterministic=float(wing_grid[ip,j]+gain[ig]),
                            bayesian=quantile(x,flat_w,.5),lower90=lo,upper90=hi))
    obj={'protocol_sha256':PROTOCOL,'data_sha256':digest(src/'Clean_FRF_ROS.unv'),'f06_sha256':digest(src/'diana2.f06'),
         'model_script_sha256':digest(ROOT/'model.py'),'run_script_sha256':digest(ROOT/'run.py'),'reader_sha256':digest(ROOT/'observations.py'),
         'bending_operator':bend_meta,'drive_geometry_map':{str(d):v for d,v in zip(drives,drive_map)},
         'motion_geometry_map':{str(s):v for s,v in zip(sensors,response_map)},'fits':fits,'predictions_db':rows}
    dump(ROOT/'predictions.json',obj)
    print('PREDICTIONS SEALED',digest(ROOT/'predictions.json'),len(rows),'rows',flush=True)

def score(src,prediction_hash):
    assert digest(ROOT/'predictions.json')==prediction_hash
    obj=json.loads((ROOT/'predictions.json').read_text())
    assert digest(src/'Clean_FRF_ROS.unv')==obj['data_sha256'] and digest(ROOT/'protocol.md')==obj['protocol_sha256']
    assert digest(ROOT/'model.py')==obj['model_script_sha256'] and digest(ROOT/'run.py')==obj['run_script_sha256']
    assert digest(ROOT/'observations.py')==obj['reader_sha256']
    target=read_curves(src/'Clean_FRF_ROS.unv',target=True)
    assert len(target)==15
    for row in obj['predictions_db']:
        observed=float(db(np.abs(target[(102,'S'),(row['site'],row['direction'])]).max()))
        row.update(observed=observed,covered90=bool(row['lower90']<=observed<=row['upper90']))
    summary={}
    for arm in ('base','extra'):
        selected=[r for r in obj['predictions_db'] if r['arm']==arm]
        sites=np.array([r['site'] for r in selected])
        for mode in ('nominal','deterministic','bayesian'):
            e=np.array([r[mode]-r['observed'] for r in selected])
            summary[arm+'_'+mode]=dict(site_median_abs_error_db=group_median(abs(e),sites),
                              site_median_bias_db=group_median(e,sites),
                              direction_median_abs_error_db=float(np.median(abs(e))))
        summary[arm+'_interval']=dict(directions_covered=sum(r['covered90'] for r in selected),
                    total_directions=len(selected),
                    mean_site_coverage=float(np.mean([np.mean([r['covered90'] for r in selected if r['site']==s]) for s in np.unique(sites)])),
                    median_width_db=float(np.median([r['upper90']-r['lower90'] for r in selected])))
    dump(ROOT/'scores.json',{'sealed_prediction_sha256':prediction_hash,'summary':summary,'rows':obj['predictions_db']})
    print(json.dumps(summary,indent=1))

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('action',choices=['predict','score']);ap.add_argument('source',type=Path)
    ap.add_argument('--sealed-hash');a=ap.parse_args()
    if a.action=='predict':run_prediction(a.source)
    else:score(a.source,a.sealed_hash)
