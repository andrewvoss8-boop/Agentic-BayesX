"""Exploratory training-only ablation. Never reads the held-out elevator or any strain."""
import sys
from pathlib import Path
import numpy as np
from external import FREQ,ROOT,external_curves,geometry,point_row,load_modes,peak_features,db,dump
def main(src):
    sensors=[2,20]
    curves=external_curves(src,set(sensors))
    drives=sorted({d for n,d in curves});sites=np.array([d[0] for d in drives])
    grid,_,_,_,shapes,omega=load_modes(src);coords=geometry(src/'Diana2_REF_acc.unv')
    outputs=np.stack([point_row((n,'+Z'),coords,grid,shapes)[0] for n in sensors])
    inputs=np.stack([point_row(d,coords,grid,shapes)[0] for d in drives])
    prod=(outputs[:,None,:]*inputs).reshape(-1,len(omega))
    obs=db(peak_features(np.array([[curves[n,d] for d in drives] for n in sensors]).transpose(2,0,1)))
    params=np.array([(s,z) for s in np.linspace(.9,1.1,21) for z in np.geomspace(.005,.06,11)])
    allr=[];w=2*np.pi*FREQ[:,None]
    for sf,z in params:
        pole=sf*omega
        h=-w**2/(pole**2-w**2+2j*z*w*pole)
        x=(h@prod.T).reshape(len(FREQ),2,len(drives))
        allr.append(db(peak_features(x))-obs)
    residual=np.asarray(allr)
    gain=np.arange(-18,19)
    # Equal weight per remaining site. Each site supplies three bands.
    rows=[]
    for arm,n in [('base',1),('extra',2)]:
        for hold in np.unique(sites):
            for omit in (False,True):
                sse=np.zeros((len(params),len(gain)))
                for site in np.unique(sites[sites!=hold]):
                    cells=[(i,j) for i in range(n) for j,d in enumerate(drives) if d[0]==site
                          and not(omit and i==0 and d in [(28,'-Y'),(29,'-Y'),(31,'-Y')])]
                    if not cells:continue
                    rs=np.stack([residual[:,i,j,:] for i,j in cells],axis=1)
                    sse+=(rs**2).mean(axis=1).sum(axis=-1)[:,None]+2*rs.mean(axis=1).sum(axis=-1)[:,None]*gain+3*gain**2
                k,ig=np.unravel_index(np.argmin(sse),sse.shape)
                rows.append(dict(arm=arm,hold=int(hold),omit_symmetry_cells=omit,freq=float(params[k,0]),damping=float(params[k,1]),gain_db=int(gain[ig])))
    dump(ROOT/'symmetry-ablation.json',{'scope':'Post-score conventional training parameters only. The three removed pairs are centreline lateral drives onto centreline vertical response. No target rescored.','rows':rows})
    for arm in ['base','extra']:
        for omit in (False,True):
            a=[r for r in rows if r['arm']==arm and r['omit_symmetry_cells']==omit]
            print(arm,omit,[(v,float(np.min([r[v] for r in a])),float(np.median([r[v] for r in a])),float(np.max([r[v] for r in a]))) for v in ['gain_db','damping','freq']])
if __name__=='__main__':main(Path(sys.argv[1]))
