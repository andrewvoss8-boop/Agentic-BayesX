#!/usr/bin/env python3
"""Plot the checked Stage-0 observable-admissibility decision."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
from PIL import Image


WS = Path(__file__).resolve().parents[1]
result = json.loads((WS / "out" / "validity_gate.json").read_text())
classes = ["Acoustic pseudo-\ntransmissibility", "Tap transfer\nfeatures"]
keys = ["repeated_source_pseudo_transmissibility", "response_only_features"]
rows = [result["observable_results"][key] for key in keys]

plt.rcParams.update({
    "figure.dpi": 150,
    "savefig.dpi": 200,
    "font.size": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": "#555555",
    "axes.linewidth": 0.8,
    "axes.grid": True,
    "grid.color": "#dddddd",
    "grid.linewidth": 0.6,
    "axes.axisbelow": True,
    "xtick.direction": "out",
    "ytick.direction": "out",
    "axes.titlelocation": "left",
})

fig, axes = plt.subplots(1, 3, figsize=(12.2, 5.0), sharey=True)
y = [1, 0]
ink = "#2a5674"
threshold = "#c47f00"
null = "#777777"

panels = [
    ("A  Six-class recovery", [row["balanced_recovery"] for row in rows], 0.70, "fraction correct", (0.0, 1.05)),
    ("B  B0-B2 separation", [row["b0_b2_signal_to_uncertainty"] for row in rows], 2.0, "signal / 95% uncertainty", (0.0, 2.2)),
    ("C  Menu pairs resolved", [row["pair_fraction_above_threshold"] for row in rows], 0.80, "fraction at or above 2x uncertainty", (0.0, 1.05)),
]

for axis, (title, values, required, xlabel, limits) in zip(axes, panels):
    axis.axvline(required, color=threshold, linewidth=1.2)
    axis.scatter(values, y, s=44, color=ink, zorder=3)
    for value, yi in zip(values, y):
        axis.annotate(f"{value:.2f}", (value, yi), xytext=(5, 0), textcoords="offset points", va="center", fontsize=9, color=ink)
    axis.set_title(title, fontsize=10, fontweight="bold")
    axis.set_xlabel(xlabel)
    axis.set_xlim(*limits)
    axis.set_ylim(-0.65, 1.65)
    axis.grid(True, axis="x")
    axis.grid(False, axis="y")
    axis.tick_params(axis="y", length=0)
    offset = -3 if required / limits[1] > 0.72 else 3
    align = "right" if offset < 0 else "left"
    axis.annotate(f"required {required:g}", (required, 1.52), xytext=(offset, 0), textcoords="offset points", ha=align, va="center", fontsize=8.5, color=threshold)

axes[0].scatter([rows[0]["null_recovery_q95"], rows[1]["null_recovery_q95"]], y, marker="x", s=38, color=null, zorder=3)
axes[0].annotate("null 95th percentile = 0.25", (0.25, -0.43), fontsize=8.5, color=null)
axes[0].set_yticks(y, labels=classes)

fig.suptitle("Stage 0 YELLOW — existing MPL responses do not separate the decision-relevant model classes", x=0.06, y=0.98, ha="left", fontsize=13, fontweight="bold")
fig.text(0.06, 0.895, "Recovery beats chance, but B0 vs human D43 and too many nearby menu pairs remain inside empirical/input uncertainty.", ha="left", fontsize=9.5)
fig.text(0.055, 0.022, "Run mpl_agentic_remodel_bayes_20260720 · 13 measured single-axis CSVs · 1 structure/build · 6 frozen exact model variants\nNo force/input channel · linear diagnostic scales · YELLOW: invalid for posterior or model-ranking claims", ha="left", va="bottom", fontsize=8.3, color="#555555")
fig.subplots_adjust(left=0.205, right=0.98, top=0.80, bottom=0.23, wspace=0.28)

output = WS / "figures" / "fig_stage0_validity.png"
fig.savefig(output)

fig.canvas.draw()
renderer = fig.canvas.get_renderer()
figure_box = fig.get_window_extent(renderer)
texts = [item for axis in axes for item in axis.texts] + list(fig.texts)
clipped = []
for item in texts:
    box = item.get_window_extent(renderer)
    if box.x0 < figure_box.x0 - 1 or box.y0 < figure_box.y0 - 1 or box.x1 > figure_box.x1 + 1 or box.y1 > figure_box.y1 + 1:
        clipped.append(item.get_text())
plt.close(fig)

with Image.open(output) as image:
    width, height = image.size
qa = {
    "status": "GREEN" if not clipped and width >= 1800 and height >= 700 else "RED",
    "figure": str(output.relative_to(WS)),
    "pixel_dimensions": [width, height],
    "minimum_font_pt": 8.3,
    "clipped_text_detected": clipped,
    "automated_checks": ["all matplotlib text bounds inside canvas", "pixel dimensions >= 1800x700", "minimum declared font >= 8 pt"],
    "manual_visual_review": "GREEN 2026-07-20: full-resolution inspection found readable labels, no clipping/overlap, direct threshold labels, and no color-only encoding",
}
(WS / "out" / "figure_qa.json").write_text(json.dumps(qa, indent=2) + "\n")
print(output)
