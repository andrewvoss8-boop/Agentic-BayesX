#!/usr/bin/env python3
"""fig_frf_overlay — held-out drive FRF: measured vs A1 vs calibrated (fold model), log-frequency,
plus a residual panel. Channel = the highest-|delta| usable Top_Brackets channel.
Data: measured caches (read-only), A0_wide__enr, calib_<fold>__xenr (this run)."""
import json
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C                                    # noqa: E402

SW, WFW = C.SW, C.WFW
WS = C.WS
FOLD = "m_xpos_990x"

caches = SW.load_caches()
c = caches[FOLD]
fc = np.asarray(c["freqs"], float)
band = np.asarray(c["band"], bool) & (fc <= 500.0)
A = C.WP.load("A0_wide__enr")
B = C.WP.load(f"calib_{FOLD}__xenr")
rowsA, colsA = SW._usable(A, c, band)
gain = {}
lg = {}
for tag, pkg in (("A1", A), ("calibrated", B)):
    H = WFW.predict_H(pkg, np.ones(len(pkg.free_names)), FOLD, fc, windowed=True)
    lg[tag] = np.log10(np.abs(H) + 1e-300)
# pick the Top_Brackets-adjacent channel with best calibrated improvement in correlation
best, bi = None, None
for r, ci in zip(rowsA, colsA):
    ym = np.log10(np.abs(c["H1"][ci][band]) + 1e-300)
    ca = np.corrcoef(lg["A1"][r][band], ym)[0, 1]
    cb = np.corrcoef(lg["calibrated"][r][band], ym)[0, 1]
    if best is None or (cb - ca) > best:
        best, bi = cb - ca, (r, ci)
r, ci = bi
ym_full = np.log10(np.abs(c["H1"][ci]) + 1e-300)
for tag in lg:
    g = float(np.mean(ym_full[band] - lg[tag][r][band]))
    gain[tag] = g

fig, (ax, axr) = plt.subplots(2, 1, figsize=(10.5, 6.4), sharex=True,
                              gridspec_kw={"height_ratios": [2.4, 1]})
f = fc[band]
ax.plot(f, ym_full[band], color="k", lw=1.1)
ax.text(f[-1], ym_full[band][-1], " measured", fontsize=8, va="center")
for tag, col in (("A1", "0.55"), ("calibrated", "#c0392b")):
    y = lg[tag][r][band] + gain[tag]
    ax.plot(f, y, color=col, lw=0.9)
    ax.text(f[-1], y[-1], f" {tag}", fontsize=8, va="center", color=col)
ax.axvspan(45, 200, color="#f2e8c9", alpha=0.5, zorder=0)
ax.text(95, ax.get_ylim()[1], "sub-200 scored band", fontsize=7.5, va="top")
ax.set_xscale("log")
ax.set_ylabel("log10 |H1|  (g/lbf, global gain applied)", fontsize=8.5)
ax.set_title(f"Held-out drive {FOLD}, DAQ ch {c['daq'][ci]} (largest calibrated improvement): "
             f"measured vs A1 vs per-fold-calibrated model", fontsize=9.5)
for tag, col in (("A1", "0.55"), ("calibrated", "#c0392b")):
    axr.plot(f, ym_full[band] - (lg[tag][r][band] + gain[tag]), color=col, lw=0.8)
axr.axhline(0, color="k", lw=0.6)
axr.set_xscale("log")
axr.set_xlabel("frequency (Hz, log)", fontsize=8.5)
axr.set_ylabel("residual (dex)", fontsize=8.5)
for a in (ax, axr):
    for s in ("top", "right"):
        a.spines[s].set_visible(False)
fig.text(0.01, 0.005,
         "Run: shocksat_formulation_calibration_20260720; exact enriched bases; ONE global gain per "
         "drive (program convention); measured = Test07 H1, coherence-certified band.", fontsize=6.8)
fig.tight_layout(rect=(0, 0.02, 1, 1))
fig.savefig(os.path.join(WS, "figures", "fig2_frf_overlay.png"), dpi=200, bbox_inches="tight")
print(f"fig2 written (channel {c['daq'][ci]}, dcorr {best:+.3f})")
