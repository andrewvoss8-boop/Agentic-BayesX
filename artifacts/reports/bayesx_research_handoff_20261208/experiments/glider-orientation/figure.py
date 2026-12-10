from pathlib import Path
import sys
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from orientation import ROOT,SITES,FREQ,external_curves,bound_arrays

def main(src):
    data=external_curves(src,{4});arr=np.load(ROOT/'sealed-curves.npz')
    fig,axes=plt.subplots(1,3,figsize=(11,4.15),sharex=True,sharey=True)
    for ax,drive in zip(axes,SITES):
        y=np.abs(data[4,(drive,'-Y')]); b=bound_arrays(arr[f'b_4_{drive}'],5)['both']
        ax.semilogy(FREQ,y,color='#0b6570',lw=1.6,label='Measured')
        ax.semilogy(FREQ,b,color='#b45b28',lw=1.5,label='5° model upper bound')
        ax.axvline(10,color='#788389',lw=.7,ls=':',zorder=-1)
        ax.set_title(f'Lateral impact at node {drive}',fontsize=11)
        ax.grid(True,which='major',alpha=.17);ax.set_xlabel('Frequency (Hz)')
        ax.spines[['top','right']].set_visible(False)
    axes[0].set_ylabel('Vertical accelerance (m/s²/N)')
    axes[0].legend(loc='lower left',fontsize=8,frameon=True)
    fig.suptitle('Aft fuselage response exceeds the tilt bound at 10 Hz',fontsize=16,fontweight='bold',y=.97)
    fig.tight_layout(rect=[0,0,1,.90]);fig.savefig(ROOT/'aft-fuselage-spectra.png',dpi=190);plt.close(fig)
if __name__=='__main__':main(Path(sys.argv[1]))
