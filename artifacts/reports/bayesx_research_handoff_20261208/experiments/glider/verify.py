"""Independently check the sealed score arithmetic and section recovery on polynomial fields."""
import json
from collections import defaultdict
from pathlib import Path
import statistics
import sys
import numpy as np
from model import load_modes,bending_row,STRAIN_SLOPE
root=Path(__file__).resolve().parent
sc=json.loads((root/'scores.json').read_text()); pr=json.loads((root/'predictions.json').read_text())
out={}
for arm in ['base','extra']:
    rows=[r for r in sc['rows'] if r['arm']==arm]
    assert len({(r['site'],r['direction']) for r in rows})==15
    for method in ['nominal','deterministic','bayesian']:
        errors=defaultdict(list)
        for r in rows: errors[r['site']].append(abs(r[method]-r['observed']))
        recomputed=statistics.median(statistics.median(v) for v in errors.values())
        np.testing.assert_allclose(recomputed,sc['summary'][arm+'_'+method]['site_median_abs_error_db'])
    assert all(r['covered90']==(r['lower90']<=r['observed']<=r['upper90']) for r in rows)
    assert len(errors)==8
g,b,p,e,sh,omega=load_modes(Path(sys.argv[1]))
pid,i,j,oy=b[2002]; length=np.linalg.norm(g[j]-g[i]); ex=(g[j]-g[i])/length
ey=oy-ex*ex.dot(oy);ey/=np.linalg.norm(ey);ez=np.cross(ex,ey)
test={n:np.zeros_like(x) for n,x in sh.items()}
for n,s in [(i,0.),(j,length)]:
    # v(s)=1+3s gives zero moment; v(s)=s²/2 gives unit curvature.
    test[n][6,:3]=(1+3*s)*ey;test[n][6,3:]=3*ez
    test[n][7,:3]=s*s/2*ey;test[n][7,3:]=s*ez
row,meta=bending_row(g,b,p,e,test)
ei=e[p[pid][0]]*p[pid][1]
np.testing.assert_allclose(row[6],0,atol=1e-8)
np.testing.assert_allclose(row[7],ei/STRAIN_SLOPE,rtol=1e-12)
print('Score arithmetic, complete 15-direction/8-site design, rigid and constant-curvature recovery passed.')
