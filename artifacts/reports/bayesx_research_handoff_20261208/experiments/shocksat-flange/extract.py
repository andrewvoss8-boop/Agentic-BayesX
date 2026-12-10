"""Recover signed dB residuals and check each result against the earlier locked score."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("study", type=Path)
parser.add_argument("plots", type=Path)
args = parser.parse_args()
sys.path.insert(0, str(args.study / "code"))
import digitize_frf as dg
import tier4_study as study

assert study.lock_ok() == (True, [])
rows = json.loads((here.parent.parent / "tier4-result/tier4_results.json").read_text())["rows"]
arrays = {}
for row in rows:
    key = row["drive"], row["node"], row["axis"]
    if key in study.SEEN or not row["qa_pass"]:
        continue
    path = args.plots / (row["drive"] + "_Impact_Comparison") / row["file"]
    im = dg.load_rgb(path)
    r0, r1, c0, c1 = dg.find_panel(im)
    grid = [r0 + i for i in dg._grid_lines(im[r0:r1+1, c0:c1+1], axis=0)
            if 3 < i < r1-r0-3]
    anchor = min(grid, key=lambda x: abs(x - (r1 + r0)//2))
    cal = dg.calibrate(im, 50., 50., 0., anchor)
    legend = (int(cal.r1 - .13 * (cal.r1 - cal.r0)), cal.r1,
              int(cal.c1 - .25 * (cal.c1 - cal.c0)), cal.c1)
    cv = dg.extract(im, cal, {"test": "black", "fem": "red"}, exclude_boxes=[legend])
    dg.classify_gaps(cv, "test", "fem")
    dg.classify_gaps(cv, "fem", "test")
    f = cv["test"]["f_hz"]
    test, fem = [dg.band_smooth_power(f, cv[k]["log10_centre"], study.SMOOTH_HZ)
                 for k in ("test", "fem")]
    diff = 20 * (test - fem)
    valid = np.isfinite(diff)
    in_band = valid & (f >= study.BAND[0]) & (f <= study.BAND[1])
    assert np.isclose(np.median(abs(diff[in_band])), row["m1_median_abs_db"], atol=1e-9, rtol=0)
    use = valid & (f >= 50) & (f < 250)
    arrays["_".join(map(str,key))] = np.vstack((f[use],diff[use]))
assert len(arrays)==262
np.savez_compressed(here / "signed-residuals.npz", **arrays)
print(f"Reproduced {len(arrays)} locked errors before extracting the four bands.")
