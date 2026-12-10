"""Plot the frozen single-sensor control for the measured right-elevator response."""
from itertools import groupby
from pathlib import Path
import hashlib
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator
import numpy as np


ROOT = Path(__file__).resolve().parent
SEALED = "091c7835430c698265027831383483b957b4f8934956cb3a8771a70a7b6115e7"
DB_TO_AMPLITUDE = 20.0


def main():
    scored = json.loads((ROOT / "external-scores.json").read_text())
    reference = hashlib.sha256((ROOT / "external-predictions.json").read_bytes()).hexdigest()
    assert scored["sealed_predictions_sha256"] == reference == SEALED
    rows = sorted((r for r in scored["rows"] if r["arm"] == "base"),
                  key=lambda r: (r["site"], r["direction"]))
    assert len(rows) == len({(r["site"], r["direction"]) for r in rows}) == 15
    measured = np.array([r["observed_peak_ms2_per_N"] for r in rows])
    measured_db = np.array([r["observed"] for r in rows])
    np.testing.assert_allclose(DB_TO_AMPLITUDE*np.log10(measured), measured_db)
    methods = [
        ("nominal", 6, "Nominal FEM + 6 dB", "D", "#a04019"),
        ("deterministic", 6, "Updated FEM + 6 dB", "s", "#1b7281"),
        ("upper90", 0, "Bayesian upper endpoint¹", "^", "#71549c"),
    ]
    bounds = np.array([10 ** ((np.array([r[field] for r in rows])+margin)/DB_TO_AMPLITUDE)
                       for field, margin, *_ in methods])
    crossings = (measured[None, :] > bounds).sum(axis=1)
    assert crossings.tolist() == [4, 0, 0]
    assert [(r["site"], r["direction"]) for r, crossed in zip(rows, measured>bounds[0])
            if crossed] == [(28, "-Y"), (31, "+X"), (31, "-Y"), (31, "-Z")]

    plot_bg = "#ffffff"
    ink = "#243242"
    fig, ax = plt.subplots(figsize=(11, 5.7), facecolor=plot_bg)
    fig.subplots_adjust(left=.105, right=.981, top=.76, bottom=.25)
    fig.text(.105, .934, "Right elevator-tip acceleration per newton of hammer force", fontsize=19,
             weight="semibold", color=ink)
    fig.text(.105, .884, "Diana 2 ground test  ·  Vertical peak, 5–50 Hz  ·  Update uses one fuselage sensor",
             fontsize=11, color="#455565")

    handles = [Line2D([], [], marker="_", linestyle="none", markeredgewidth=2.5,
                      markersize=14, color=ink, label="Measured peak")]
    x, groups = [], []
    next_x = 0.
    for site, grouped in groupby(rows, key=lambda r: r["site"]):
        group = list(grouped)
        points = next_x + np.arange(len(group))
        x.extend(points)
        groups.append((site, points))
        next_x = points[-1] + 1.42
    assert len(groups) == 8
    x = np.array(x)
    for index, (site, points) in enumerate(groups):
        first, last = points[0]-.47, points[-1]+.47
        if index % 2 == 0:
            ax.axvspan(first, last, color="#f1f4f5", zorder=0, lw=0)
        ax.plot([first+.05, last-.05], [-.09,-.09], transform=ax.get_xaxis_transform(),
                color="#aab4bc", lw=1, clip_on=False)
        ax.text(np.mean(points), -.138, f"Site {site}", transform=ax.get_xaxis_transform(),
                ha="center", va="center", color="#465464", fontsize=9)
    ax.hlines(measured, x-.38, x+.38, color=ink, lw=2.4, zorder=4)
    for vals, offset, (_, _, label, marker, color) in zip(bounds, (-.23, 0., .23), methods):
        ax.scatter(x+offset, vals, s=40, marker=marker, edgecolor=color, facecolor="white",
                   linewidth=1.5, zorder=5)
        handles.append(Line2D([], [], marker=marker, ls="none", color=color,
                              markerfacecolor="white", markeredgewidth=1.5, label=label))

    ax.set_yscale("log")
    ticks = [3, 5, 10, 20, 50, 100, 200, 400]
    ax.set_ylim(3, 420)
    ax.yaxis.set_major_locator(FixedLocator(ticks))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f"{y:g}"))
    ax.yaxis.set_minor_locator(NullLocator())
    ax.grid(axis="y", color="#d7dde0", lw=.7)
    ax.set_axisbelow(True)
    ax.set_ylabel("Peak accelerance (m/s²/N)", fontsize=10.5, color=ink, labelpad=10)
    ax.set_xlim(x[0]-.53, x[-1]+.53)
    ax.set_xticks(x, [r["direction"].replace("-", "−") for r in rows], fontsize=9)
    ax.tick_params(axis="both", length=0, pad=5, labelcolor=ink)
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(.10,.845),
               frameon=False, ncol=4, fontsize=10, columnspacing=1.5, handletextpad=.35)
    fig.text(.105, .102, "Measured peaks above each bound, out of 15 directions     "
             f"nominal {crossings[0]}   ·   updated {crossings[1]}   ·   Bayesian {crossings[2]}",
             fontsize=11, color=ink, weight="semibold")
    fig.text(.105, .047, "¹ Upper endpoint of the central 90% posterior predictive interval. "
             "Each black bar marks one measured peak for the indicated hammer direction.",
             fontsize=9.2, color="#465464")
    fig.savefig(ROOT/"calibrated-envelope.png", dpi=220, facecolor=plot_bg)
    plt.close(fig)


if __name__ == "__main__":
    main()
