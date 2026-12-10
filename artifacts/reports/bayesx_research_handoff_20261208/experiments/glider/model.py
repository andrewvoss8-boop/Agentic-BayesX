"""Published Nastran normal modes and an independently calibrated wing section."""
from pathlib import Path
import re
import numpy as np

STRAIN_SLOPE = 0.38546452  # N m per microstrain, RI_ADS
FREQUENCY = np.arange(50,501)*0.1
BANDS = [(5,15),(15,30),(30,50)]
AXIS = {'X':0,'Y':1,'Z':2}

def geometry(file):
    points={}
    with file.open() as stream:
        for line in stream:
            if line.strip()=='2411':
                break
        for line in stream:
            if line.strip()=='-1':
                break
            points[int(line.split()[0])]=np.fromstring(next(stream),sep=' ')
    return points

def scalar(x):
    try:
        return float(x)
    except ValueError:
        return float(re.sub(r'(?<=[\d.])([-+]\d+)$',r'E\1',x.strip()))

def load_modes(directory):
    grid={};bar={};prop={};modulus={}
    for line in (directory/'Diana2.bdf').read_text().splitlines():
        fields=[line[i:i+8].strip() for i in range(0,len(line),8)]
        if not fields: continue
        if fields[0]=='GRID':
            grid[int(fields[1])]=np.array([scalar(x) for x in fields[3:6]])
        elif fields[0]=='CBAR':
            bar[int(fields[1])]=(int(fields[2]),int(fields[3]),int(fields[4]),np.array([scalar(x) for x in fields[5:8]]))
        elif fields[0]=='PBAR':
            prop[int(fields[1])]=int(fields[2]),scalar(fields[4])
        elif fields[0]=='MAT1':
            modulus[int(fields[1])]=scalar(fields[2])
    number=0;omega=np.zeros(30);shapes={n:np.full((30,6),np.nan) for n in grid}
    f06=(directory/'diana2.f06').read_text().splitlines()
    ix=next(i for i,l in enumerate(f06) if 'R E A L   E I G E N V A L U E S' in l)+3
    for row in f06[ix:ix+30]:
        mode,_,_,w,_,mass,_=map(float,row.split())
        assert abs(mass-1)<1e-8
        omega[int(mode)-1]=w
    for line in f06:
        if 'R E A L   E I G E N V E C T O R' in line:
            number=int(line.split()[-1])
        elif number and re.match(r'^\s*\d+\s+G\s+',line):
            fields=line.split()
            shapes[int(fields[0])][number-1]=list(map(float,fields[2:8]))
    assert np.all(np.isfinite(list(shapes.values()))) and len(shapes)==230
    omega[:6]=0
    return grid,bar,prop,modulus,shapes,omega

def point_row(channel,coords,grid,shapes):
    node,direction=channel
    point=coords[node]
    nearest=min(grid,key=lambda g:np.linalg.norm(grid[g]-point))
    arm=point-grid[nearest]
    translated=shapes[nearest][:,:3]+np.cross(shapes[nearest][:,3:],arm)
    return translated[:,AXIS[direction[-1]]] * (-1 if direction.startswith('-') else 1), (nearest,float(np.linalg.norm(arm)))

def bending_row(grid,bar,prop,modulus,shapes):
    # Element 2002 straddles the certified y station on the main right wing spar.
    pid,ga,gb,orient=bar[2002]
    delta=grid[gb]-grid[ga]; length=np.linalg.norm(delta); ex=delta/length
    ey=orient-ex*np.dot(ex,orient);ey/=np.linalg.norm(ey)
    ez=np.cross(ex,ey);t=(0.409-grid[ga][1])/delta[1]
    assert 0<t<1
    a,b=shapes[ga],shapes[gb]
    curvature=((12*t-6)*(a[:,:3]@ey)+(6-12*t)*(b[:,:3]@ey))/length**2
    curvature+=((6*t-4)*(a[:,3:]@ez)+(6*t-2)*(b[:,3:]@ez))/length
    mid,i1=prop[pid]; ei=modulus[mid]*i1
    # Exactly zero strain for rigid translation or rotation. f06 rounding leaves residuals.
    rigid_roundoff=float(np.max(np.abs(curvature[:6]*ei)))
    curvature[:6]=0
    return curvature*ei/STRAIN_SLOPE,dict(element=2002,length_m=length,t=t,EI1_Nm2=ei,
        rigid_roundoff_before_zero_Nm_per_modal_coordinate=rigid_roundoff)

def frequency_responses(freq_scale,damping,omega,products,target=False):
    w=2*np.pi*FREQUENCY
    natural=omega*freq_scale
    h=1/(natural[None,:]**2-w[:,None]**2+2j*damping*w[:,None]*natural[None,:])
    # Curvature times EI for bending, twice differentiated motion for accelerometers.
    factor=freq_scale**2 if target else -w[:,None]**2
    return (factor*h) @ products.T

def peaks(curves):
    maxima=[]
    for i,(lo,hi) in enumerate(BANDS):
        mask=(FREQUENCY>=lo)&((FREQUENCY<=hi) if i==2 else (FREQUENCY<hi))
        maxima.append(np.max(np.abs(curves[mask]),axis=0))
    return np.stack(maxima,axis=-1)

def db(a):
    assert np.all(np.asarray(a)>0)
    return 20*np.log10(a)
