#!/usr/bin/env python3
"""fig_posterior — calibrated parameters vs priors, with the NUTS convergence verdict printed ON
the figure (worst-case R-hat/ESS next to intervals; not-trustworthy label if non-converged).
Data: out/calib/nuts_samples.npz + out/nuts_diagnostics.json + out/calib/fold_*/phi.json."""
import json
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

WS = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
nd = json.load(open(os.path.join(WS, "out", "nuts_diagnostics.json")))["attempts"][-1]
z = np.load(os.path.join(WS, "out", "calib", "nuts_samples.npz"))
br_s, ts_s = np.asarray(z["br"]), np.asarray(z["ts"])          # (chains, draws, R)
pids = json.load(open(os.path.join(WS, "out", "calib", "fold_m_xpos_990x", "phi.json")))["pids"]
maps = {f["fold"]: f for f in
        (json.load(open(os.path.join(WS, "out", "calib", f"fold_{k}", "phi.json")))
         for k in ("m_xpos_990x", "m_zpos_990z", "m_ypos_990y", "m_zpos_900z"))}
R = len(pids)
TS0 = 5.0 / 6.0
conv = nd["converged"]
tag = ("CONVERGED" if conv else
       f"NOT CONVERGED — intervals NOT trustworthy (max R-hat {nd['max_rhat']:.2f}, "
       f"min ESS {nd['min_ess']:.0f}, div {100*nd['divergence_frac']:.1f}%)")

fig, axes = plt.subplots(2, R, figsize=(2.1 * R, 5.4), sharey="row")
xg = np.linspace(0.65, 1.5, 300)
prior_br = np.exp(-0.5 * (np.log(xg) / 0.15) ** 2) / (xg * 0.15 * np.sqrt(2 * np.pi))
for j, pid in enumerate(pids):
    ax = axes[0, j]
    s = br_s[..., j].ravel()
    ax.hist(s, bins=40, density=True, color="#c0392b", alpha=0.45)
    ax.plot(xg, prior_br, color="0.3", lw=1.0)
    for k, f in maps.items():
        ax.axvline(f["br"][j], color="#2e7d52", lw=0.7, alpha=0.8)
    ax.set_title(f"br {pid}", fontsize=8.5)
    ax.set_yticks([])
    ax.tick_params(labelsize=7)
    ax = axes[1, j]
    s = ts_s[..., j].ravel()
    ax.hist(s, bins=40, density=True, color="#c0392b", alpha=0.45)
    ax.axhline(1.0 / (5.0 - TS0), color="0.3", lw=1.0)
    for k, f in maps.items():
        ax.axvline(f["ts_vals"][j], color="#2e7d52", lw=0.7, alpha=0.8)
    ax.set_title(f"ts {pid}", fontsize=8.5)
    ax.set_yticks([])
    ax.tick_params(labelsize=7)
axes[0, 0].set_ylabel("br (12I/t³ scale)", fontsize=8)
axes[1, 0].set_ylabel("ts_t (κ)", fontsize=8)
fig.suptitle(
    f"Formulation posterior, fold m_xpos_990x (train = other 3 drives) — NUTS 4 chains: {tag}\n"
    "red = posterior samples · gray line = prior (LogNormal(0,0.15) / Uniform(5/6,5)) · "
    "green lines = the four per-fold MAPs used for exact scoring", fontsize=8.6)
fig.text(0.01, 0.005,
         "Run: shocksat_formulation_calibration_20260720. Posterior on the PROJECTED forward "
         "(search device); reported scores are exact-basis only.", fontsize=6.5)
fig.tight_layout(rect=(0, 0.02, 1, 0.9))
fig.savefig(os.path.join(WS, "figures", "fig3_posterior.png"), dpi=200, bbox_inches="tight")
print("fig3 written; converged =", conv)
