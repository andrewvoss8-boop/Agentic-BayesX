"""Score Orion peak-mobility transfer with one independent sweep per observation."""
import csv
import json
import math
from pathlib import Path

import numpy as np
from scipy.stats import norm, t

DIR = Path(__file__).resolve().parent
ALPHA = 0.1


def forecast(train, family):
    n = len(train)
    mean, std = np.mean(train), np.std(train, ddof=1)
    if family == "normal_plugin":
        multiplier = norm.ppf(1 - ALPHA / 2)
    else:
        multiplier = t.ppf(1 - ALPHA / 2, n - 1) * math.sqrt(1 + 1 / n)
    return float(mean), float(mean - std*multiplier), float(mean + std*multiplier)


def assessment(rows):
    a = np.asarray(rows)
    y, mu, lower, upper = a.T
    miss = np.maximum(lower-y, 0) + np.maximum(y-upper, 0)
    return dict(n=len(a), covered=int(np.sum(miss == 0)),
                median_abs_error=float(np.median(abs(y-mu))),
                mean_width=float(np.mean(upper-lower)),
                mean_interval_score=float(np.mean(upper-lower+2/ALPHA*miss)),
                predictions=[list(map(float, row)) for row in a])


def evaluate(train, target, family, leave_one_out=False):
    rows=[]
    for i,y in enumerate(target):
        x=np.delete(train,i) if leave_one_out else train
        rows.append((y,*forecast(x,family)))
    return assessment(rows)


def main():
    with (DIR/'figure_peaks.csv').open() as f:
        records=list(csv.DictReader(f))
    result={'alpha':ALPHA,'prediction_columns':['observed','centre','lower','upper'],
            'data_source':'Teloli thesis, figures 58 and 59, measured peaks digitised from vector paths',
            'descriptive':{},'predictions':{}}
    # Table 5 and Table 6 provide an independent check against each peak extraction.
    checks={(20,10,'retighten'):(-13.10,.36),(20,10,'rebuild'):(-12.26,.87),
            (80,10,'rebuild'):(-10.45,.55),(80,250,'rebuild'):(-14.80,.22)}
    for (torque,force,protocol),(source_mean,source_std) in checks.items():
        subset=[r for r in records if (int(r['torque_cNm']),int(r['excitation_mN']),r['protocol'])==(torque,force,protocol)]
        values=np.array([float(r['peak_mobility_db']) for r in subset])
        hz=np.array([float(r['peak_hz']) for r in subset])
        assert abs(np.mean(values)-source_mean)<.011 and abs(np.std(values,ddof=1)-source_std)<.011
        key=f'{torque}cNm_{force}mN_{protocol}'
        result['descriptive'][key]=dict(n=len(subset),mean_db=float(values.mean()),sd_db=float(values.std(ddof=1)),
            mean_hz=float(hz.mean()),sd_hz=float(hz.std(ddof=1)),table_mean_db=source_mean,
            table_sd_db=source_std)
        if protocol=='rebuild':
            result['predictions'][key+'_loo']={
                family:evaluate(values,values,family,True) for family in ['normal_plugin','predictive_t']}
    same=[r for r in records if r['protocol']=='retighten']
    different=[r for r in records if r['torque_cNm']=='20' and r['protocol']=='rebuild']
    for field in ['peak_mobility_db','peak_hz']:
        y=np.array([float(r[field]) for r in different]); x=np.array([float(r[field]) for r in same])
        result['predictions']['retighten_to_rebuild_'+field]={
            family:evaluate(x,y,family) for family in ['normal_plugin','predictive_t']}
    # Independently simulate the posterior predictive with the reference prior.
    # This is a numerical check of the closed-form interval, not a second experiment.
    y=np.array([float(r['peak_mobility_db']) for r in same])
    rng=np.random.default_rng(49)
    variance=((len(y)-1)*np.var(y,ddof=1))/rng.chisquare(len(y)-1,400000)
    mu=rng.normal(y.mean(),np.sqrt(variance/len(y)))
    z=rng.normal(mu,np.sqrt(variance))
    simulated=np.quantile(z,[.05,.95])
    theoretical=forecast(y,'predictive_t')[1:]
    assert max(abs(simulated-theoretical))<.02
    result['independent_check']={'posterior_simulation_db':list(simulated),'closed_form_db':theoretical}
    (DIR/'scores.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
