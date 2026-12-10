#!/usr/bin/env python3
"""fig_control_check — the F0 discriminating evidence: (left) winner vs control-region delta with
the pre-registered 50% rule; (right) per-region per-channel improvement of the winner.
Data: out/partials/f0ctrl_p203.json, pilot pinned, out/f0/check_c_residual_signature.json."""
import json
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

WS = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
cc = json.load(open(os.path.join(WS, "out", "f0", "check_c_residual_signature.json")))
A1 = 0.11368464966420273
ctrl = json.load(open(os.path.join(WS, "out", "partials", "f0ctrl_p203.json")))["exact_sub200"]
win = 0.18477  # pilot pinned mr2_elem5 (identity re-score |d|=0.0)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.4), gridspec_kw={"width_ratios": [1, 1.6]})
dw, dc = win - A1, ctrl - A1
ax1.barh([1, 0], [dw, dc], color=["#c0392b", "0.55"], height=0.55)
ax1.set_yticks([1, 0])
ax1.set_yticklabels(["winner regions\n(601+401+302)", "CONTROL: thin welded\nwall PID 203"],
                    fontsize=8.5)
ax1.axvline(0.5 * dw, color="k", lw=1.0, ls="--")
ax1.text(0.5 * dw, 1.45, "pre-registered 50% rule", fontsize=7.5, ha="center")
ax1.text(dw, 1, f" +{dw:.4f}", va="center", fontsize=8.5)
ax1.text(dc, 0, f" +{dc:.4f} = {100*dc/dw:.0f}% of winner", va="center", fontsize=8.5)
ax1.set_xlabel("Δ exact sub-200 P1′ vs A1 (same edit values br 1.233, ts 5.0)", fontsize=8.5)
ax1.set_title("F0 check (a): the gain is mostly GENERIC", fontsize=9.5)
for s in ("top", "right", "left"):
    ax1.spines[s].set_visible(False)

reg = cc["per_region_axis_delta_P1p"]
ks = list(reg)[:10]
means = [reg[k]["mean_delta"] for k in ks]
ns = [reg[k]["n"] for k in ks]
cols = ["#c0392b" if k.split("|")[0] in ("Top_Brackets", "Cross_Beam", "Angle_Brackets") else
        ("#e67e22" if k.split("|")[0] in ("Rectangular_Plates", "Top_Circular_Plate") else "0.55")
        for k in ks]
ax2.barh(range(len(ks))[::-1], means, color=cols, height=0.6)
ax2.set_yticks(range(len(ks))[::-1])
ax2.set_yticklabels([f"{k}  (n={n})" for k, n in zip(ks, ns)], fontsize=8)
ax2.set_xlabel("mean per-channel Δ P1′ (mr2_elem5 − A1), held-out sub-200", fontsize=8.5)
ax2.set_title("F0 check (c): graded toward mechanism regions, but diffuse", fontsize=9.5)
for s in ("top", "right", "left"):
    ax2.spines[s].set_visible(False)
fig.text(0.01, 0.005,
         "Run: shocksat_formulation_calibration_20260720; exact-basis LODO; red = winner regions, "
         "orange = F0-added regions, gray = others. F0 verdict: EFFECTIVE-PROXY.", fontsize=6.8)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(os.path.join(WS, "figures", "fig5_control_check.png"), dpi=200, bbox_inches="tight")
print("fig5 written")
