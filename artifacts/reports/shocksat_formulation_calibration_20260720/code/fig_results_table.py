#!/usr/bin/env python3
"""fig_results_table — the pre-registered results table as a figure (paired deltas +- SE),
plus per-fold dots. Data: out/results_table.json + out/verdicts.json (this run)."""
import json
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

WS = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
T = json.load(open(os.path.join(WS, "out", "results_table.json")))
V = json.load(open(os.path.join(WS, "out", "verdicts.json")))
DEV = ["m_xpos_990x", "m_zpos_990z", "m_ypos_990y", "m_zpos_900z"]
arms = T["arms"]


def folds(arm, conv, band):
    key = f"{band}_folds"
    if arm == "random_prior":
        d = arms[arm]["standard_best" if conv == "standard" else "refit_best"][key]
    else:
        d = arms[arm][conv][key]
    return np.array([d[k] for k in DEV])


rows = []
labels = []
for arm, lab in (("A1", "A1 baseline"), ("mr2_elem5", "mr2_elem5 (lucky draw)"),
                 ("calibrated", "CALIBRATED (this card)"), ("random_prior", "random-prior best")):
    for conv in ("standard", "refit"):
        for band in ("sub200", "b200_500"):
            f = folds(arm, conv, band)
            rows.append((arm, conv, band, f))
    labels.append(lab)

fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.6), sharey=True)
colors = {"A1": "0.45", "mr2_elem5": "#7a6fbe", "calibrated": "#c0392b", "random_prior": "#2e7d52"}
for ax, band, bl in zip(axes, ("sub200", "b200_500"), ("sub-200 Hz (the F1/F2/F3 band)",
                                                       "200–500 Hz (F4, no bar)")):
    y = 0
    yt, ytl = [], []
    for arm, lab in (("A1", "A1"), ("mr2_elem5", "mr2_elem5"), ("calibrated", "calibrated"),
                     ("random_prior", "prior-draw best")):
        for conv, mk in (("standard", "o"), ("refit", "s")):
            f = folds(arm, conv, band)
            ax.scatter(f, [y] * 4, s=18, marker=mk, color=colors[arm], alpha=0.55, zorder=3)
            ax.scatter([f.mean()], [y], s=95, marker=mk, color=colors[arm], zorder=4,
                       edgecolor="k", linewidth=0.6)
            ax.text(0.985, y, f"{f.mean():+.3f}", transform=ax.get_yaxis_transform(),
                    fontsize=7.5, va="center", ha="right", color=colors[arm])
            yt.append(y)
            ytl.append(f"{lab} · {conv}")
            y -= 1
        y -= 0.45
    ax.set_yticks(yt)
    ax.set_yticklabels(ytl, fontsize=8)
    ax.axvline(0, color="0.85", lw=0.8, zorder=1)
    ax.set_xlabel("held-out P1′ (per-fold dots, big marker = 4-fold mean)", fontsize=8.5)
    ax.set_title(bl, fontsize=9.5)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
f1, f3 = V["F1"], V["F3"]
fig.suptitle(
    f"Exact-basis LODO P1′ — F1 (calibrated−A1, std): {f1['delta_mean']:+.4f}±{f1['delta_se']:.4f} "
    f"→ {'MET' if f1['met'] else 'NOT MET'} ·  F3 (refit): {f3['delta_mean']:+.4f}±{f3['delta_se']:.4f} "
    f"→ {'MET' if f3['met'] else 'NOT MET'} ·  sampler {V['sampler_status']}", fontsize=9)
fig.text(0.01, 0.005,
         "Run: shocksat_formulation_calibration_20260720; 4 LODO folds, single campaign; scores "
         "exact-basis only; A1/mr2 pinned rows re-verified by identity re-score (|d|=0.0).",
         fontsize=6.6)
fig.tight_layout(rect=(0, 0.02, 1, 0.94))
fig.savefig(os.path.join(WS, "figures", "fig4_results_table.png"), dpi=200, bbox_inches="tight")
print("fig4 written")
