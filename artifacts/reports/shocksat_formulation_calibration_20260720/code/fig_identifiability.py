#!/usr/bin/env python3
"""fig_identifiability — strain-energy fractions of the split blocks + local FIM spectrum vs prior
precision (D17 caveat printed). Data: out/identifiability.json (this run)."""
import json
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

WS = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
d = json.load(open(os.path.join(WS, "out", "identifiability.json")))
se = d["strain_energy_fracs"]
fim = d["fim"]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2))
ks = sorted(se, key=lambda k: -se[k]["max_frac"])
vals = [se[k]["max_frac"] for k in ks]
cols = ["#c0392b" if k.startswith("Ab") else "#2e6fbe" for k in ks]
ax1.barh(range(len(ks))[::-1], vals, color=cols, height=0.6)
ax1.set_yticks(range(len(ks))[::-1])
ax1.set_yticklabels([k.replace("Ab_", "bend Δ ").replace("As_", "shear Δ ") for k in ks],
                    fontsize=7.5)
ax1.set_xscale("log")
ax1.set_xlabel("max |strain-energy fraction| over sub-200 modes (per unit knob)", fontsize=8)
ax1.set_title("Which knob stores energy in which modes (red=bend, blue=shear)", fontsize=9)
w = np.asarray(fim["eigenvalues"])
ax2.semilogy(range(1, len(w) + 1), np.sort(w)[::-1], "o-", color="0.3", ms=4, lw=0.8)
ax2.axhline(fim["prior_precision_br"], color="#c0392b", lw=1.0, ls="--")
ax2.text(len(w) * 0.55, fim["prior_precision_br"] * 1.4,
         f"prior precision (br): {fim['prior_precision_br']:.0f}", fontsize=8, color="#c0392b")
ax2.set_xlabel("FIM eigenvalue rank", fontsize=8.5)
ax2.set_ylabel("eigenvalue of $J^T\\Sigma^{-1}J$", fontsize=8.5)
ax2.set_title(f"LOCAL FIM at fold-1 MAP: {fim['n_combos_above_prior_precision']}/{len(w)} "
              "combinations above prior precision", fontsize=9)
for a in (ax1, ax2):
    for s in ("top", "right"):
        a.spines[s].set_visible(False)
fig.text(0.01, 0.005,
         "Run: shocksat_formulation_calibration_20260720. CAVEAT (D17): local FIM at one MAP at the "
         "realized sigma_e=0.5 dex floor; local stiffness does NOT certify global identification.",
         fontsize=6.8)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(os.path.join(WS, "figures", "fig6_identifiability.png"), dpi=200, bbox_inches="tight")
print("fig6 written")
