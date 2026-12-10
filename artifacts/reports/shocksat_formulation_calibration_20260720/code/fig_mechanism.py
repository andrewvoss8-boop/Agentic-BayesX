#!/usr/bin/env python3
"""fig_mechanism — schematic of the formulation edit and its F0 status (no numeric run data;
per the Plot Gate a pure schematic needs no invalidity flag, but the F0 verdict is printed)."""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

WS = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
f0 = json.load(open(os.path.join(WS, "out", "f0_verdict.json")))

fig, ax = plt.subplots(figsize=(9.5, 7.2))
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.axis("off")


def box(x, y, w, h, label, fc="0.92", lw=1.0, fs=9):
    ax.add_patch(plt.Rectangle((x, y), w, h, fc=fc, ec="0.25", lw=lw))
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=fs)


# structure stack (schematic, not to scale)
box(3.4, 0.4, 3.2, 1.6, "bottom box (steel, welded)\nPIDs 101–106")
box(3.6, 2.0, 2.8, 3.4, "top box = welded AL tube\n0.125-in walls, PIDs 201–206")
box(3.75, 3.6, 2.5, 0.28, "cross plate 401 — flat 0.125-in sheet,\nBOLTED on angle legs", fc="#f4c7c7", fs=7)
box(3.62, 3.32, 0.55, 0.26, "302/301\nangle brkts", fc="#f4c7c7", fs=6)
box(5.85, 3.32, 0.55, 0.26, "302/301\nangle brkts", fc="#f4c7c7", fs=6)
box(4.35, 5.4, 1.3, 1.7, "601: four 1.0-in\nmachined GUSSETS\n(2.31 lb each)", fc="#f4c7c7", fs=7)
box(3.5, 7.1, 3.0, 0.3, "tray plate 701 (0.777 in, 28 bolts)", fc="#fde8c7", fs=7)
box(3.9, 7.4, 2.2, 0.55, "dish + mass sims", fc="0.95", fs=7)
box(2.6, 4.3, 0.8, 1.4, "501 rect.\nplates\n0.777 in", fc="#fde8c7", fs=6.5)
box(6.6, 4.3, 0.8, 1.4, "501 rect.\nplates\n0.777 in", fc="#fde8c7", fs=6.5)

ax.annotate("hammer drives:\n+X, +Y, +Z(990), +Z(900)", xy=(3.4, 1.2), xytext=(0.5, 1.0),
            fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.8))
ax.text(0.3, 9.6, "The formulation edit (winner mr2_elem5, now calibrated over 6 regions):",
        fontsize=10, weight="bold")
ax.text(0.3, 8.55,
        "PSHELL knobs, both EXACTLY linear in K (fe_core):\n"
        r"  bend_ratio (12I/t$^3$):  $D_b = E\,t^3\,\mathrm{br}/(12(1-\nu^2))$"
        "  — br>1 = section bending-stiffer than uniform t\n"
        r"  ts_t (TS/T = $\kappa$):  $D_s = G\,\kappa\,t$"
        "  — $\\kappa\\to$ large = Kirchhoff limit (shear-rigid)",
        fontsize=8.5, va="top")
ax.text(0.3, 7.0, "red = winner regions\norange = F0-added\n(mechanism+residual)", fontsize=7.5)
ax.text(0.3, 0.25,
        f"F0 verdict: {f0['verdict']} — labeled calibration device, NOT a physical correction\n"
        "(control region on a thin welded wall reproduced 57% of the winner's gain).\n"
        "Sources: dwgs 1288613/14/15, pptx s58/s61, deck PSHELLs (references/shocksat_hardware/); "
        "schematic, not to scale.",
        fontsize=7.5)
fig.savefig(os.path.join(WS, "figures", "fig1_mechanism.png"), dpi=200, bbox_inches="tight")
print("fig1 written")
