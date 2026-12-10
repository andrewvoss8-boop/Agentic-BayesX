"""Post-score empirical hammer-only check at the one site with X, Y and Z impacts."""
from pathlib import Path
import sys,json
import numpy as np
from scipy.optimize import minimize
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'glider'))
from external import external_curves,FREQ

def main(src):
    nodes=[2,4,29]
    obs=external_curves(src,set(nodes))
    both={}
    for n in nodes:
        y=obs[n,(31,'-Y')]
        # Unit vectors of measured control directions, +X and −Z.
        H=np.stack([obs[n,(31,'+X')],obs[n,(31,'-Z')]],axis=1)
        both[n]=y,H
    y0,H0=both[2];cap=np.sin(np.deg2rad(5))
    def loss(a):return np.mean(abs((H0@(cap*a))-y0)**2)/np.mean(abs(y0)**2)
    fit=minimize(loss,[0.,0.],method='SLSQP',constraints=[{'type':'ineq','fun':lambda v:1-v@v}],
                 bounds=[(-1.,1.),(-1.,1.)],options={'ftol':1e-12})
    assert fit.success
    u=fit.x*cap
    rows=[]
    for n,(y,H) in both.items():
        # Assume zero true H_z,-Y and isolated tilt of the −Y hammer. The other two
        # directions must be aligned and the transfer path unchanged across the impacts.
        bound=np.linalg.norm(H,axis=1)*cap
        i=np.argmax(abs(y))
        opt=abs(y[i])/max(1e-20,np.linalg.norm(H[i]))
        pred=H@u
        rows.append(dict(node=n,freq_hz=float(FREQ[i]),observed=float(abs(y[i])),bound_at_peak=float(bound[i]),
            max_bound=float(bound.max()),measured_x_at_peak=float(abs(H[i,0])),measured_negative_z_at_peak=float(abs(H[i,1])),
            necessary_tilt_deg=float(np.rad2deg(np.arcsin(opt))) if opt<=1 else None,
            fitted_relative_complex_rms=float(np.linalg.norm(y-pred)/np.linalg.norm(y)),
            fitted_frac=float(abs(np.vdot(y,pred))**2/(np.vdot(y,y).real*np.vdot(pred,pred).real)),
            observed_energy_above_bound=float(np.sum(abs(y[abs(y)>bound])**2)/np.sum(abs(y)**2))))
    data={'scope':'Post-score same-structure hammer-only check, site 31. Other two hits and receiver assumed aligned; an actual cross-axis structural term is set to zero under this hypothesis.',
          'fit_node2_x_and_negative_z_components':u.tolist(),'fit_angle_deg':float(np.rad2deg(np.arcsin(np.linalg.norm(u)))),'rows':rows}
    (ROOT/'measured-hammer-check.json').write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps(data,indent=2))
if __name__=='__main__':main(Path(sys.argv[1]))
