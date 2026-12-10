"""Draw the two held-out predictions using the retained thesis measurements."""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

DIR=Path(__file__).resolve().parent
records=list(csv.DictReader((DIR/'figure_peaks.csv').open()))
scores=json.loads((DIR/'scores.json').read_text())['predictions']
fig,axes=plt.subplots(2,1,figsize=(7,4.2),layout='constrained')
for ax,(field,name) in zip(axes,[('peak_mobility_db','Peak mobility (dB)'),('peak_hz','Frequency at the peak (Hz)')]):
    held=scores['retighten_to_rebuild_'+field]['predictive_t']
    _,centre,lo,hi=held['predictions'][0]
    ax.axvspan(lo,hi,color='#DCE9F1')
    ax.axvline(centre,color='#4F728B',lw=1.1,linestyle='--')
    for group,pos,color in [('retighten',1,'#1C4866'),('rebuild',0,'#B34C28')]:
        values=[float(r[field]) for r in records if r['torque_cNm']=='20' and r['protocol']==group]
        shifts=[-.11,-.035,.04,.115]
        ax.scatter(values,[pos+s for s in shifts],s=43,color=color,edgecolor='white',linewidth=.7,zorder=3)
    ax.set_yticks([0,1],['Complete rebuild','Retighten only'])
    ax.set_ylim(-.38,1.38)
    ax.set_xlabel(name,fontsize=10)
    ax.spines[['top','right','left']].set_visible(False)
    ax.tick_params(axis='y',length=0)
    ax.ticklabel_format(axis='x',style='plain',useOffset=False)
fig.suptitle('Can one assembly predict the next?\n20 cN·m bolt torque and 10 mN excitation',fontsize=13)
fig.text(.5,-.04,'Each dot is one sweep. Shading is the 90% prediction interval fitted to retightenings.',ha='center',fontsize=9)
fig.savefig(DIR/'rebuild-transfer.png',dpi=180,bbox_inches='tight',facecolor='white')
