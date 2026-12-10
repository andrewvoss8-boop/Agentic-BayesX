"""Fold-independent FE observation operators and the sealed fresh-station comparison."""
import argparse
from collections import defaultdict
import hashlib
import itertools
import json
from pathlib import Path
import sys
import numpy as np
from scipy.io import loadmat

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'glider'))
from model import geometry, load_modes, point_row, FREQUENCY
from observations import read_curves, channel

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def midwing_strain(grid, bars, prop, modulus, shapes, slope):
    element=2007
    pid, n1, n2, orientation = bars[element]
    p1,p2=grid[n1],grid[n2]
    length=np.linalg.norm(p2-p1)
    s=(.863-p1[1])/(p2[1]-p1[1])
    assert 0 < s < 1
    ex=(p2-p1)/length
    ey=orientation - ex*(ex@orientation)
    ey/=np.linalg.norm(ey)
    ez=np.cross(ex,ey)
    # Second derivative of Hermite interpolation of transverse displacement.
    t1,t2=shapes[n1],shapes[n2]
    curvature=((12*s-6)*(t1[:,:3]@ey)+(6-12*s)*(t2[:,:3]@ey))/length**2
    curvature+=((6*s-4)*(t1[:,3:]@ez)+(6*s-2)*(t2[:,3:]@ez))/length
    material, inertia=prop[pid]
    h=modulus[material]*inertia*curvature/slope
    h[:6]=0
    return h
def predict(source, calibration):
    assert digest(here/'protocol.md')=='0a9fc03b63c83b3daf6fb5c08bbab044f83fb6c7de69e8a59e91389e30489962'
    data=read_curves(source/'Clean_FRF_ROS.unv')
    grid,bars,prop,modulus,shapes,omega=load_modes(source)
    slope=float(loadmat(str(calibration),simplify_cells=True)['LoadCalib']['RM_ADS']['Coeffs']['Bending'][0])
    bend=midwing_strain(grid,bars,prop,modulus,shapes,slope)
    cm=geometry(source/'Clean_FRF_ROS.unv')
    cf=geometry(source/'Diana2_REF_acc.unv')
    w=2*np.pi*FREQUENCY
    modal_receptance=1/(omega**2-w[:,None]**2+2j*.02*w[:,None]*omega)
    rec=np.array([point_row((n,'+Z'),cm,grid,shapes)[0] for n in (2,8)])
    rows=[]
    for drive in sorted({d for _,d in data}):
        b,_=point_row(drive,cf,grid,shapes)
        q=modal_receptance*b
        observed=np.stack([data[((n,'+Z'),drive)] for n in (2,8)],axis=1)
        for n in (1,2):
            A=-w[:,None,None]**2 * rec[None,:n,:]
            motion=(A @ q[:,:,None])[:,:,0]
            R=np.diag(.05**2 * np.mean(np.abs(motion)**2,axis=0))
            for family in ('single_force','stochastic_modal_forces'):
                # Project each covariance factor before forming its Gram matrix.
                # This preserves the rank-one structure even at a modal cancellation.
                gram=motion[:,:,None]*motion[:,None,:].conj()
                cross=(q@bend)[:,None]*motion.conj()
                if family=='stochastic_modal_forces':
                    modal_power=np.abs(q)**2
                    gram+=np.einsum("fim,fm,fjm->fij",A,modal_power,A.conj())
                    cross+=np.einsum("m,fm,fim->fi",bend,modal_power,A.conj())
                weights=np.linalg.solve(gram+R,observed[:,:n,None])[:,:,0]
                conditional=np.sum(cross*weights,axis=1)
                if family=='single_force':
                    # Independent scalar least-squares reference with the same regularizer.
                    inv=1/np.diag(R)
                    alpha=np.sum(motion.conj()*inv*observed[:,:n],axis=1)/(1+np.sum(np.abs(motion)**2*inv,axis=1))
                    assert np.allclose(conditional,(q@bend)*alpha,rtol=1e-8,atol=1e-12)
                peak=np.argmax(abs(conditional))
                rows.append({'node':drive[0],'dir':drive[1],'sensors':n,'method':family,
                             'predicted_peak':float(abs(conditional[peak])),'peak_hz':float(FREQUENCY[peak])})
    out={'protocol_sha256':digest(here/'protocol.md'),'code_sha256':digest(Path(__file__)),
         'source_uff_sha256':digest(source/'Clean_FRF_ROS.unv'),'calibration_sha256':digest(calibration),
         'RM_Nm_per_microstrain':slope,'predictions':rows}
    (here/'predictions.json').write_text(json.dumps(out,indent=2)+'\n')
    print(digest(here/'predictions.json'),len(rows),'predictions')
def score(source,seal):
    path=here/'predictions.json'
    assert digest(path)==seal
    predicted=json.loads(path.read_text())
    assert predicted['code_sha256']==digest(Path(__file__))
    assert predicted['source_uff_sha256']==digest(source/'Clean_FRF_ROS.unv')
    truth={}
    with (source/'Clean_FRF_ROS.unv').open() as stream:
        for line in stream:
            if line.strip()!='58':continue
            h=[v.strip() for v in itertools.islice(stream,11)]
            response,drive=map(channel,h[0].removeprefix('FRF for ').split('/'))
            if response!=(112,'S'):continue
            assert h[8].split()[-1]=='uE' and h[6].split()[1]=='2561'
            lines=[]
            for line in stream:
                if line.strip()=='-1':break
                lines.append(line)
            nums=np.fromstring(' '.join(lines),sep=' ')
            assert nums.size>=5122 and np.all(nums[5122:]==0)
            vals=np.hypot(nums[:5122:2],nums[1:5122:2])[50:501]
            i=np.argmax(vals)
            truth[drive]=(float(vals[i]),float(FREQUENCY[i]))
    assert len(truth)==15
    groups=defaultdict(lambda:defaultdict(list))
    bydrive=[]
    for r in predicted['predictions']:
        value,f=truth[r['node'],r['dir']]
        e=20*np.log10(r['predicted_peak']/value)
        groups[r['method']+'/'+str(r['sensors'])][r['node']].append((e,r['peak_hz']-f))
        bydrive.append({**r,'observed_peak':value,'observed_peak_hz':f,'error_db':e})
    summary={}
    for k,v in groups.items():
        summary[k]={}
        for metric,col,absolute in [('peak_amplitude_abs_db',0,True),('peak_amplitude_signed_db',0,False),
                                   ('peak_frequency_abs_hz',1,True)]:
            per_site={site:float(np.median(np.abs(np.array(a)[:,col]) if absolute else np.array(a)[:,col])) for site,a in v.items()}
            summary[k][metric]=float(np.median(list(per_site.values())))
            if metric=='peak_amplitude_abs_db':summary[k]['abs_db_by_drive_site']=per_site
    result={'scores':summary,'by_drive':bydrive,'seal':seal}
    (here/'scores.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(summary,indent=1))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=['predict','score']);p.add_argument('source',type=Path)
    p.add_argument('--calibration',type=Path);p.add_argument('--seal')
    a=p.parse_args()
    if a.action=='predict':predict(a.source,a.calibration)
    else:score(a.source,a.seal)
