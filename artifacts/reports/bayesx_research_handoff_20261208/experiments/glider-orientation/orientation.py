"""Transfer nominal aircraft accelerance through real sensor and hammer orientations."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
from itertools import islice
import numpy as np
from scipy.optimize import minimize,brentq
ROOT=Path(__file__).resolve().parent
GLIDER=ROOT.parent/'glider'
sys.path.insert(0,str(GLIDER))
from external import external_curves,FREQ
from model import geometry,point_row,load_modes
from observations import channel

PROTOCOL='daacd6b06ed66342686af5709c09715227db899f3898495acb631df5441dac26'
SITES=[28,29,31]
RECEIVERS=[2,4,29]
CAPS=[1,3,5]

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save(path,obj):
    path.write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')

def matrices(src):
    grid,_,_,_,sh,omega=load_modes(src)
    coords=geometry(src/'Diana2_REF_acc.unv')
    w=2*np.pi*FREQ[:,None]
    dyn=-w**2/(omega**2-w**2+2j*.02*w*omega)
    def phi(n):
        return np.stack([point_row((n,'+'+a),coords,grid,sh)[0] for a in 'XYZ'])
    allsites=sorted(set(SITES+[6,12,14,18]))
    return {(n,d):np.einsum('fm,im,jm->fij',dyn,phi(n),phi(d),optimize=True)
            for n in RECEIVERS for d in allsites}

def complex_corr(a,b):
    denom=np.linalg.norm(a)*np.linalg.norm(b)
    return np.vdot(a,b)/denom if denom>0 else 0j

def convention(a,h):
    report=[]
    for conj in (False,True):
        for sign in (1,-1):
            checks=[]
            for (n,(site,axis)),curve in sorted(a.items()):
                if axis[-1]!='Z':continue
                x=h[n,site][:,2,2] * (-1 if axis[0]=='-' else 1)
                if conj:x=np.conj(x)
                checks.append([site,axis,float(complex_corr(curve,sign*x).real)])
            report.append(dict(conjugate=conj,sign=sign,mean=float(np.mean([r[2] for r in checks])),individual=checks))
    return max(report,key=lambda item:item['mean']),report

def rotate(h,u):
    sy,fx,fz=u
    receiver=np.array([0.,sy,np.sqrt(max(0.,1-sy*sy))])
    force=np.array([fx,-np.sqrt(max(0.,1-fx*fx-fz*fz)),fz])
    return np.einsum('i,fij,j->f',receiver,h,force,optimize=False)

def linear_terms(h):
    return np.stack([-h[:,1,1],h[:,2,0],h[:,2,2]],axis=1)

def fit_angle(ht,yt,cap):
    sincap=np.sin(np.deg2rad(cap))
    scales=[np.sqrt(np.mean(np.abs(y)**2)) for y in yt]
    X=np.concatenate([linear_terms(m)/s for m,s in zip(ht,scales)])
    ytlin=np.concatenate([(y+m[:,2,1])/s for m,y,s in zip(ht,yt,scales)])
    design=np.concatenate([X.real,X.imag]); target=np.r_[ytlin.real,ytlin.imag]
    sing=np.linalg.svd(design,compute_uv=False);unc=np.linalg.lstsq(design,target,rcond=1e-10)[0]
    def loss(u):
        return np.mean([np.mean(np.abs((rotate(m,u)-y)/s)**2) for m,y,s in zip(ht,yt,scales)])
    start=np.clip(unc,-sincap,sincap)
    if np.linalg.norm(start[1:])>sincap:start[1:]*=sincap/np.linalg.norm(start[1:])
    # Optimize in coordinates scaled by the cap so the constraint has unit radius.
    def objective(x):return loss(x*sincap)
    candidates=[]
    for seed in [start/sincap,np.zeros(3),np.array([0.,.5,-.5])]:
        fit=minimize(objective,seed,method='SLSQP',bounds=[(-1,1)]*3,
            constraints=[{'type':'ineq','fun':lambda v:1-v[1:]@v[1:]}],
            options={'ftol':1e-12,'maxiter':180})
        if fit.success and (fit.x[1:]@fit.x[1:])<1+1e-7:
            candidates.append(fit)
    if not candidates:raise RuntimeError('No feasible orientation solution')
    best=min(candidates,key=lambda r:r.fun)
    vec=best.x*sincap
    per_degree=np.linalg.norm(design,axis=0)*np.pi/180
    return vec,dict(sensor_y_deg=float(np.rad2deg(np.arcsin(vec[0]))),
                hammer_total_deg=float(np.rad2deg(np.arcsin(np.linalg.norm(vec[1:])))),
                force_x_direction_cosine=float(vec[1]),force_z_direction_cosine=float(vec[2]),
                mean_normalized_complex_mse=float(best.fun),
                design_singular_values=sing.tolist(),condition=float(sing[0]/sing[-1]),
                training_column_norm_per_degree=per_degree.tolist(),number_converged_starts=len(candidates))

def bounds(h):
    # Each tangent plane has a real unit vector; complex 2-norm is a safe upper bound.
    nominal=np.abs(h[:,2,1])
    sensor=np.linalg.norm(h[:,:2,1],axis=1)
    hammer=np.linalg.norm(h[:,2,:][:,[0,2]],axis=1)
    second=np.linalg.svd(h[:,:2,:][:,:,[0,2]],compute_uv=False)[:,0]
    return nominal,sensor,hammer,second

def bound_arrays(parts,cap):
    base,sensor,hammer,second=parts
    s=np.sin(np.deg2rad(cap))
    return {'sensor_only':base+s*sensor,'hammer_only':base+s*hammer,
            'both':base+s*(sensor+hammer)+s**2*second}

def predict(src):
    assert digest(ROOT/'protocol.md')==PROTOCOL
    dev=external_curves(src,{2})
    hraw=matrices(src);c,controls=convention(dev,hraw)
    hs={k:c['sign']*(v.conj() if c['conjugate'] else v) for k,v in hraw.items()}
    fits=[];arr={}
    for held in SITES:
        train=[d for d in SITES if d!=held]
        for cap in CAPS:
            u,r=fit_angle([hs[2,d] for d in train],[dev[2,(d,'-Y')] for d in train],cap)
            fits.append(dict(held=held,cap=cap,**r))
            for node in RECEIVERS:
                arr[f'p_{node}_{held}_{cap}']=rotate(hs[node,held],u)
        for node in RECEIVERS:
            parts=bounds(hs[node,held])
            arr[f'b_{node}_{held}']=np.stack(parts)
    # NumPy archive path may have embedded timestamps; the manifest fixes this concrete artifact.
    np.savez_compressed(ROOT/'sealed-curves.npz',**arr)
    lock={'protocol_sha256':PROTOCOL,'code_sha256':digest(Path(__file__)),
          'dependency_sha256':{n:digest(GLIDER/n) for n in ['external.py','model.py','observations.py','run.py']},
          'archive_sha256':digest(src/'ref_selected.unv'),'mode_sha256':digest(src/'diana2.f06'),'deck_sha256':digest(src/'Diana2.bdf'),
          'geometry_sha256':digest(src/'Diana2_REF_acc.unv'),'sealed_curves_sha256':digest(ROOT/'sealed-curves.npz'),
          'phase_convention':c,'convention_controls':controls,'fits':fits}
    save(ROOT/'lock.json',lock)
    print('SEALED',digest(ROOT/'lock.json'),'Shared orientation from separate drive and node 2 only.',flush=True)

def repeats(src):
    data={}
    with (src/'ref_selected.unv').open() as f:
        for line in f:
            if line.strip()!='58':continue
            head=[l.strip() for l in islice(f,11)]
            (n,axis),drv=map(channel,head[0].removeprefix('FRF for ').split('/'))
            if axis!='+Z' or n not in RECEIVERS or drv!=(28,'-Y'):continue
            ls=[]
            for v in f:
                if v.strip()=='-1':break
                ls.append(v)
            a=np.fromstring(' '.join(ls),sep=' ')
            assert head[8].split()[-1]=='g' and head[9].split()[-1]=='N'
            data.setdefault(n,[]).append((a[:2050:2]+1j*a[1:2050:2])[20:201]*9.80665)
    summaries=[]
    for n,ys in data.items():
        y,z=ys; corr=complex_corr(y,z)
        summaries.append(dict(node=n,complex_frac=float(abs(corr)**2),signed_complex_correlation_real=float(corr.real),
            relative_repeat_difference=float(np.linalg.norm(y-z)/np.sqrt((np.linalg.norm(y)**2+np.linalg.norm(z)**2)/2)),
            peak_ratio_db=float(20*np.log10(np.abs(y).max()/np.abs(z).max()))))
    return summaries

def score(src,lock_hash):
    assert digest(ROOT/'lock.json')==lock_hash
    meta=json.loads((ROOT/'lock.json').read_text())
    assert digest(Path(__file__))==meta['code_sha256'] and digest(ROOT/'protocol.md')==PROTOCOL
    assert digest(src/'ref_selected.unv')==meta['archive_sha256'] and digest(ROOT/'sealed-curves.npz')==meta['sealed_curves_sha256']
    assert all(digest(GLIDER/n)==h for n,h in meta['dependency_sha256'].items())
    obs=external_curves(src,set(RECEIVERS)); val=np.load(ROOT/'sealed-curves.npz')
    result=[]
    for node in RECEIVERS:
        for d in SITES:
            y=obs[node,(d,'-Y')];mag=np.abs(y);power=mag**2
            i=int(np.argmax(mag));parts=val[f'b_{node}_{d}']
            capfit=lambda deg:bound_arrays(parts,deg)['both'][i]-mag[i]
            mincap=(0. if capfit(0)>=0 else float(brentq(capfit,0,90)) if capfit(90)>=0 else None)
            row=dict(node=node,drive=d,peak_hz=float(FREQ[i]),measured_peak=float(mag[i]),
                    nominal_peak=float(parts[0].max()),necessary_deg_each_at_peak=mincap,
                    worstcase_firstorder_peak_per_degree={'sensor_only':float(parts[1].max()*np.pi/180),
                    'hammer_only':float(parts[2].max()*np.pi/180),'both':float((parts[1]+parts[2]).max()*np.pi/180)},caps={})
            for cap in CAPS:
                est=val[f'p_{node}_{d}_{cap}']
                a=bound_arrays(parts,cap);cc=complex_corr(y,est)
                row['caps'][str(cap)]=dict(peak_bound={k:float(v.max()) for k,v in a.items()},
                    at_measured_peak_bound={k:float(v[i]) for k,v in a.items()},
                    measured_energy_on_lines_above_bound=float(power[mag>a['both']].sum()/power.sum()),
                    unavoidable_relative_rms_if_cap=float(np.linalg.norm(np.maximum(mag-a['both'],0))/np.linalg.norm(y)),
                    predicted_peak=float(abs(est).max()),complex_relative_rms=float(np.linalg.norm(est-y)/np.linalg.norm(y)),
                    frac=float(abs(cc)**2),signed_complex_correlation_real=float(cc.real))
            result.append(row)
    summ={}
    for node in RECEIVERS:
        rows=[r for r in result if r['node']==node]
        for cap in CAPS:
            t=[r['caps'][str(cap)] for r in rows]
            summ[f'{node}_{cap}']=dict(median_complex_relative_rms=float(np.median([v['complex_relative_rms'] for v in t])),
                median_frac=float(np.median([v['frac'] for v in t])),
                peaks_within_bound_at_peak=sum(r['measured_peak']<=v['at_measured_peak_bound']['both'] for r,v in zip(rows,t)),
                peaks_within_bound_any_frequency=sum(r['measured_peak']<=v['peak_bound']['both'] for r,v in zip(rows,t)))
    save(ROOT/'results.json',{'sealed_manifest_sha256':lock_hash,'summary':summ,'per_curve':result,'repeat28':repeats(src)})
    for r in result:
        v=r['caps']['5']
        print(r['node'],r['drive'], 'meas',round(r['measured_peak'],2), 'hz',r['peak_hz'],'cap nec',r['necessary_deg_each_at_peak'],
            '5deg bound at peak',round(v['at_measured_peak_bound']['both'],2),'NRMSE',round(v['complex_relative_rms'],3),'FRAC',round(v['frac'],3))
    print('Conventions:',meta['phase_convention'])
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('action',choices=['predict','score']);ap.add_argument('source',type=Path)
    ap.add_argument('--sealed');a=ap.parse_args()
    if a.action=='predict':predict(a.source)
    else:score(a.source,a.sealed)
