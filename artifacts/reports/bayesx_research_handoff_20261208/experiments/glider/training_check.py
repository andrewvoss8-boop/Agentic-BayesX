"""Check how the nominal calibrated motion peaks enter the frozen fitting objective."""
import sys
from pathlib import Path
import numpy as np
from external import external_curves,FREQ,ROOT,point_row,geometry,load_modes,peak_features,db,dump

def main(src):
    motion=external_curves(src,{2,20})
    grid,_,_,_,shapes,omega=load_modes(src)
    coords=geometry(src/'Diana2_REF_acc.unv')
    rows=[]
    for (sensor,drive),measured in motion.items():
        output=point_row((sensor,'+Z'),coords,grid,shapes)[0]
        force=point_row(drive,coords,grid,shapes)[0]
        w=2*np.pi*FREQ[:,None]
        h=-w**2/(omega**2-w**2+2j*.02*w*omega)
        predicted=h@(output*force)
        error=db(peak_features(predicted))-db(peak_features(measured))
        rows.append(dict(sensor=sensor,site=drive[0],axis=drive[1],delta=error.tolist()))
    dump(ROOT/'external-training-check.json',{'description':'Post-score nominal FEM minus measured reference peak amplitudes in the three fixed training bands; motion only.','rows':rows})
if __name__=='__main__':main(Path(sys.argv[1]))
