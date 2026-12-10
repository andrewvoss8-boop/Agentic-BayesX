"""Post-score, motion-only metrology diagnostic. Use nearest matched station labels within 2 cm.
Compare at exact shared 0.5-Hz frequencies in 5–50 Hz; combine repeats at a fixed drive by median.
No strain file values are read. No fitted transfer coefficient is used to revise a blind score.
"""
from collections import defaultdict
from itertools import islice
from pathlib import Path
import sys,json
import numpy as np
from model import geometry,load_modes,point_row,frequency_responses
from observations import read_curves,channel

def main(src):
    internal=read_curves(src/'Clean_FRF_ROS.unv')
    icoord=geometry(src/'Clean_FRF_ROS.unv')
    rcoord=geometry(src/'Diana2_REF_acc.unv')
    g,_,_,_,sh,wn=load_modes(src)
    matched=defaultdict(list)
    with (src/'ref_selected.unv').open() as f:
        for line in f:
            if line.strip()!='58':continue
            header=[l.strip() for l in islice(f,11)]
            response,drive=map(channel,header[0].removeprefix('FRF for ').split('/'))
            if (response,drive) not in internal:continue
            if np.linalg.norm(icoord[response[0]]-rcoord[response[0]])>.02:continue
            assert header[8].split()[-1]=='g' and header[9].split()[-1]=='N'
            assert header[6].split()[:3]==['5','1025','1']
            assert np.isclose(float(header[6].split()[4]),.25)
            data=[]
            for line in f:
                if line.strip()=='-1':break
                data.append(line)
            nums=np.fromstring(' '.join(data),sep=' ')
            assert len(nums)>=2050 and np.all(nums[2050:]==0)
            ref=np.abs(nums[0:2050:2]+1j*nums[1:2050:2])[20:201:2] * 9.80665
            assert len(ref)==91
            motion=np.abs(internal[response,drive][::5])
            phi=point_row(response,rcoord,g,sh)[0]*point_row(drive,rcoord,g,sh)[0]
            nominal=np.abs(frequency_responses(1.,.02,wn,phi[None,:])[::5,0])
            def db_rms(a,b):return float(10*np.log10(np.sum(a**2)/np.sum(b**2)))
            high=ref>=np.quantile(ref,.75)
            metrics=[db_rms(ref,motion),np.median(20*np.log10(ref[high]/motion[high])),20*np.log10(ref.max()/motion.max()),
                     np.corrcoef(np.log(ref),np.log(motion))[0,1],db_rms(nominal,ref)]
            matched[response,drive].append(metrics)
    rows=[]
    for (response,drive),vals in sorted(matched.items()):
        rms,high,peak,corr,model=np.median(vals,axis=0)
        rows.append(dict(response=response[0],drive=drive[0],direction=drive[1],reference_runs=len(vals),
                    ref_over_internal_rms_db=rms,strong_quartile_ratio_db=high,peak_ratio_db=peak,
                    log_magnitude_correlation=corr,nominal_over_ref_rms_db=model))
    fields=['ref_over_internal_rms_db','strong_quartile_ratio_db','peak_ratio_db','log_magnitude_correlation','nominal_over_ref_rms_db']
    out={'unique_sensor_drive_pairs':len(rows),'sensor_nodes':sorted(set(r['response'] for r in rows)),
         'unique_drive_directions':len(set((r['drive'],r['direction']) for r in rows)),
         'summary_p10_median_p90':{k:np.percentile([r[k] for r in rows],[10,50,90]).tolist() for k in fields},'rows':rows}
    dest=Path(__file__).resolve().parent/'cross-system.json'
    dest.write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
    print({k:v for k,v in out.items() if k!='rows'})
if __name__=='__main__':main(Path(sys.argv[1]))
