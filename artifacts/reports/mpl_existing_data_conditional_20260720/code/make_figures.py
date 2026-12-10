#!/usr/bin/env python3
"""REPORT stage figures (10 required). Tufte checklist applied: direct labels, small multiples, minimal
non-data ink, documented scales; log frequency axes for frequency-domain panels; linear axes for loss/weight
diagnostics (stated). Every figure carries the run id, dataset/fold, and the status stamp
"YELLOW — existing-data-only, no external validation". No decorative color; grayscale-legible hues.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fem  # noqa: E402
from tmcmc import FOLDS, SEEDS, tau_for  # noqa: E402

WS = fem.WS
FIG = WS / "figures"
FIG.mkdir(exist_ok=True)
CK = WS / "checkpoints"
RUN = "mpl_existing_data_conditional_20260720"
STAMP = "YELLOW — existing-data-only, no external validation"
PHYSICAL = ["B0", "B1", "B2", "M1_feet_boundary", "M2_shield_connectivity"]
NEGATIVE = ["N1_shield_t_half", "N2_missing_white_box", "N3_missing_valve_assembly"]
ALL_MODELS = PHYSICAL + NEGATIVE
REAL_FOLDS = [f for f in FOLDS if f != "all_families"]
SHORT = {"B0": "B0", "B1": "B1", "B2": "B2", "M1_feet_boundary": "M1", "M2_shield_connectivity": "M2",
         "N1_shield_t_half": "N1", "N2_missing_white_box": "N2", "N3_missing_valve_assembly": "N3"}
COL = {"B0": "#444444", "B1": "#1b6ca8", "B2": "#b2182b", "M1_feet_boundary": "#2e7d32",
       "M2_shield_connectivity": "#7b3294", "N1_shield_t_half": "#999999",
       "N2_missing_white_box": "#bbbbbb", "N3_missing_valve_assembly": "#cccccc"}
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": False, "figure.dpi": 150})

OBS = {k: np.array(v) for k, v in json.loads(
    (WS / "out" / "features" / "observed_features.json").read_text())["observed_features_hz"].items()}
FS = json.loads((WS / "out" / "scores" / "fold_scores.json").read_text())
PB = json.loads((WS / "out" / "scores" / "paired_bootstrap.json").read_text())["per_fold"]
WEI = json.loads((WS / "out" / "scores" / "weights.json").read_text())
EXF = json.loads((WS / "out" / "exact" / "exact_features.json").read_text())
GAP = json.loads((WS / "out" / "exact" / "exact_reduced_gap.json").read_text())
SE = json.loads((WS / "out" / "identifiability" / "strain_energy.json").read_text())
FIM = json.loads((WS / "out" / "identifiability" / "fim.json").read_text())
AC = json.loads((WS / "out" / "robustness" / "acoustic_robustness.json").read_text())
DR = json.loads((WS / "out" / "data_removal_widening.json").read_text())
DIAG = json.loads((WS / "out" / "sampler" / "sampler_diagnostics.json").read_text())
FLOOR = json.loads((WS / "out" / "features" / "discrepancy_floor.json").read_text())


def stamp(fig, extra=""):
    fig.text(0.005, 0.005, f"{RUN} · {STAMP}{(' · ' + extra) if extra else ''}",
             fontsize=6.5, color="#666666")


def fig01():
    fig, ax = plt.subplots(figsize=(8.2, 5.2))
    ax.axis("off")
    boxes = [
        (0.05, 0.80, "Frozen model menu M\nB0 B1 B2 M1 M2 (+N1-N3 controls)\nclass-defining scalars FIXED"),
        (0.05, 0.52, "Common update θ (6 log stiffness multipliers)\nlog θ_g ~ Normal(0, 0.12)  [legacy prior]\nmasses, damping ζ=3% FIXED"),
        (0.05, 0.22, "Modeled transfer accelerance H(f; θ, M)\nsame excitation→response path as each tap\n0.4 Hz grid, 5–90 Hz → peak SET"),
        (0.62, 0.80, "13 response-only records (1 build)\n15 tap paths, 5 response families\nno force channel, no output pairs"),
        (0.62, 0.52, "Observed peak sets (registered hits)\nhit-bootstrap uncertainty\nheld family LEFT OUT of fitting"),
        (0.62, 0.22, "Generalized-Bayes update\np_τ(θ|D,M) ∝ p(θ|M)·exp[−L²/2τ²]\nτ_fold = max(0.7172%, fold q95)"),
    ]
    for x, y, t in boxes:
        ax.add_patch(plt.Rectangle((x, y - 0.13), 0.34, 0.17, fill=False, lw=0.8, ec="#555555"))
        ax.text(x + 0.17, y - 0.045, t, ha="center", va="center", fontsize=8)
    for (x0, y0, x1, y1) in [(0.22, 0.67, 0.22, 0.61), (0.22, 0.39, 0.22, 0.31),
                             (0.79, 0.67, 0.79, 0.61), (0.39, 0.17, 0.60, 0.17),
                             (0.79, 0.39, 0.79, 0.31)]:
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="->", lw=0.8, color="#555555"))
    ax.text(0.5, 0.965, "Run-specific graphical model: fixed class + common properties → same-path transfer "
                        "features vs response-only observed features under a discrepancy floor",
            ha="center", fontsize=9)
    ax.text(0.5, 0.05, "L = equal-response-family mean symmetric capped feature distance [%]; five "
                       "leave-one-family-out folds; weights are loss-tempered plausibility weights, "
                       "NOT probabilities a model is true.", ha="center", fontsize=8)
    stamp(fig, "schematic (no numeric data)")
    fig.savefig(FIG / "fig01_graphical_model.png", bbox_inches="tight")
    plt.close(fig)


def fig02():
    fams = fem.FAMILIES
    fig, axes = plt.subplots(len(fams), 1, figsize=(8.5, 10.5), sharex=True)
    for ax, fam in zip(axes, fams):
        fold = f"fold_hold_{fam}"
        paths = [p for p, (_r, _e, f2) in fem.TAP_PATHS.items() if f2 == fam]
        yt, yl = [], []
        y = 0
        for p in paths:
            obs = OBS[p]
            ax.plot(obs, np.full(obs.size, y), "|", ms=11, color="black", mew=1.6)
            for cid in PHYSICAL:
                yy = y - 0.14 - 0.14 * PHYSICAL.index(cid)
                pred = np.array(EXF[cid][fold].get(p, []))
                if pred.size:
                    ax.plot(pred, np.full(pred.size, yy), "|", ms=7, color=COL[cid], mew=1.1)
            yt.append(y - 0.3)
            yl.append(p.replace("__", "→"))
            y -= 1.0
        ax.set_yticks(yt)
        ax.set_yticklabels(yl, fontsize=7)
        ax.set_xscale("log")
        ax.set_xlim(5, 90)
        ax.set_title(f"held family: {fam} (models calibrated WITHOUT this family)", fontsize=8, loc="left")
    for cid in PHYSICAL:
        axes[0].plot([], [], "|", color=COL[cid], label=SHORT[cid])
    axes[0].legend(loc="upper right", fontsize=7, ncol=5, frameon=False)
    axes[-1].set_xlabel("frequency [Hz] (log axis; project rule for frequency domain)")
    fig.suptitle("Observed vs predicted same-path transfer features — all five held families\n"
                 "black = observed peaks; colors = B0/B1/B2/M1/M2 predicted same-path features (exact solves at calibrated θ)", fontsize=10)
    stamp(fig, "13 records, within-run repeats only")
    fig.savefig(FIG / "fig02_observed_vs_predicted.png", bbox_inches="tight")
    plt.close(fig)


def fig03():
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    xs = np.arange(len(REAL_FOLDS))
    for i, cid in enumerate(ALL_MODELS):
        off = (i - 3.5) * 0.09
        means, ses = [], []
        for f in REAL_FOLDS:
            arr = np.array(PB[cid][f])
            means.append(arr.mean())
            ses.append(arr.std(ddof=1) / np.sqrt(len(arr)))
        ls = "o" if cid in PHYSICAL else "x"
        ax.errorbar(xs + off, means, yerr=ses, fmt=ls, ms=4, color=COL[cid], lw=1, capsize=0,
                    label=SHORT[cid], alpha=0.55 if cid in NEGATIVE else 1.0)
    fin = GAP["finalists"]
    ax.set_xticks(xs)
    ax.set_xticklabels([f.replace("fold_hold_", "hold ") for f in REAL_FOLDS], fontsize=8)
    ax.set_ylabel("held-out equal-family feature loss [%] (linear; lower = better)")
    ax.axhline(FLOOR["inherited_global_floor_percent"], color="#888888", lw=0.7, ls=":")
    ax.text(len(REAL_FOLDS) - 0.4, FLOOR["inherited_global_floor_percent"], "empirical floor τ", fontsize=7,
            va="bottom", ha="right", color="#666666")
    ax.legend(ncol=8, fontsize=7, frameon=False, loc="upper left")
    ax.set_title(f"Per-fold held-out losses (mean ± bootstrap SE of 400 resamples) · plausibility set: "
                 f"{[SHORT[c] for c in fin]} · N1–N3 = validity-only controls (never finalists)", fontsize=9)
    stamp(fig, "bootstrap seed 20260720")
    fig.savefig(FIG / "fig03_fold_losses.png", bbox_inches="tight")
    plt.close(fig)


def fig04():
    labels = ["τ×1 (primary)", "τ×2", "τ×4", "equal-weight"]
    keysets = [WEI["loss_tempered_plausibility_weights"], WEI["sensitivity"]["tau_x2"],
               WEI["sensitivity"]["tau_x4"], WEI["sensitivity"]["equal_weight"]]
    fig, axes = plt.subplots(1, len(labels), figsize=(10.5, 3.4), sharey=True)
    for ax, lab, ks in zip(axes, labels, keysets):
        mat = np.array([[ks[f][m] for m in PHYSICAL] for f in REAL_FOLDS])
        for j, m in enumerate(PHYSICAL):
            ax.plot(range(len(REAL_FOLDS)), mat[:, j], "o-", ms=3, lw=0.9, color=COL[m])
            ax.text(len(REAL_FOLDS) - 0.85, mat[-1, j], SHORT[m], fontsize=7, color=COL[m], va="center")
        ax.set_title(lab, fontsize=8)
        ax.set_xticks(range(len(REAL_FOLDS)))
        ax.set_xticklabels([f.replace("fold_hold_", "") for f in REAL_FOLDS], fontsize=6.5, rotation=45)
        ax.set_ylim(0, 1)
    axes[0].set_ylabel("loss-tempered plausibility weight\n(NOT probability a model is true)")
    fig.suptitle("Model weights across discrepancy-floor sensitivity (linear axes; per fold)", fontsize=9.5)
    stamp(fig, "weights from TMCMC generalized evidence; B0 = labeled point hypothesis")
    fig.savefig(FIG / "fig04_weights_sensitivity.png", bbox_inches="tight")
    plt.close(fig)


def fig05():
    rng = np.random.default_rng(20260720)
    n_mc = 20000
    bins = 60
    x = np.linspace(-0.8, 0.8, 400)
    fig, ax = plt.subplots(figsize=(7.0, 3.6))
    for sd, c, lab in [(0.06, "#999999", "sd 0.06"), (0.12, "#1b6ca8", "sd 0.12 (primary)"),
                       (0.24, "#cccccc", "sd 0.24")]:
        ax.plot(x, np.exp(-x ** 2 / (2 * sd ** 2)) / (sd * np.sqrt(2 * np.pi)), color=c, lw=1.2)
        ax.text(2.6 * sd, 0.55 / sd, lab, fontsize=7.5, color=c)
    mc = rng.normal(0, 0.12, n_mc)
    ax.hist(mc, bins=bins, density=True, histtype="step", color="#b2182b", lw=0.8)
    ax.text(-0.62, 2.6, f"MC prior histogram\nn={n_mc}, {bins} bins\n(sampling diagnostic —\n"
                        "jaggedness is MC noise,\nnot prior structure)", fontsize=7.5, color="#b2182b")
    ax.set_xlabel("log stiffness multiplier θ_g (dimensionless, linear axis)")
    ax.set_ylabel("prior density")
    ax.set_title("Analytic priors (legacy engineering scale, NOT informed by current scores) + labeled "
                 "high-sample MC histogram", fontsize=9)
    stamp(fig)
    fig.savefig(FIG / "fig05_priors.png", bbox_inches="tight")
    plt.close(fig)


def fig06():
    upd = ["B1", "B2", "M1_feet_boundary", "M2_shield_connectivity"]
    fig, axes = plt.subplots(2, 2, figsize=(10, 7.6))
    fig.subplots_adjust(hspace=0.75, top=0.86)
    est = DIAG["numerically_established"]
    for ax, cid in zip(axes.flat, upd):
        data = []
        for f in REAL_FOLDS:
            th = np.vstack([np.load(CK / "tmcmc" / f"{cid}__{f}__s{s}.npz")["theta"] for s in SEEDS])
            data.append(th)
        pooled = np.vstack(data)
        parts = ax.violinplot([pooled[:, j] for j in range(6)], showmedians=True, widths=0.8)
        for pc in parts["bodies"]:
            pc.set_facecolor(COL[cid])
            pc.set_alpha(0.4)
        for k in ("cmedians", "cbars", "cmins", "cmaxes"):
            parts[k].set_color(COL[cid])
            parts[k].set_linewidth(0.8)
        ax.axhline(0, color="#888888", lw=0.6, ls=":")
        for sd in (0.12, -0.12):
            ax.axhline(sd, color="#bbbbbb", lw=0.5, ls="--")
        ax.set_xticks(range(1, 7))
        ax.set_xticklabels([g.replace("K_", "") for g in fem.COMMON], fontsize=6.5, rotation=30)
        ax.set_title(f"{SHORT[cid]} pooled generalized posterior (5 folds × 3 seeds; dashes = prior ±1 SD)",
                     fontsize=8)
        ax.set_ylabel("log multiplier", fontsize=7.5)
    fig.suptitle(f"Generalized-posterior parameter marginals + population diagnostics — numerically "
                 f"established: {est} (final-level acceptance & 3-seed spread rules; see "
                 f"sampler_diagnostics.json; broad marginals = under-identification finding)", fontsize=9)
    stamp(fig, "loss-tempered generalized posterior; intervals are NOT measurement-likelihood posteriors")
    fig.savefig(FIG / "fig06_posterior_diagnostics.png", bbox_inches="tight")
    plt.close(fig)


def fig07():
    se_b0 = SE["per_class"]["B0"]
    freqs = se_b0["mode_freqs_hz"]
    mat = np.array([se_b0["fractions"][g] for g in fem.COMMON] + [se_b0["remainder_fraction"]])
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 3.9), gridspec_kw={"width_ratios": [1.6, 1]})
    im = ax1.imshow(mat, aspect="auto", cmap="viridis", vmin=0, vmax=1)
    ax1.set_yticks(range(7))
    ax1.set_yticklabels([g.replace("K_", "") for g in fem.COMMON] + ["remainder"], fontsize=7.5)
    ax1.set_xticks(range(len(freqs)))
    ax1.set_xticklabels([f"{f:.0f}" for f in freqs], fontsize=6, rotation=90)
    ax1.set_xlabel("B0 calibration-mode frequency [Hz] (categorical order; values labeled)")
    ax1.set_title("Modal strain-energy fraction f(i,g) per 5–90 Hz mode (B0)", fontsize=8.5)
    fig.colorbar(im, ax=ax1, shrink=0.85, label="fraction")
    for f in REAL_FOLDS:
        ev = np.array(FIM["eigenvalues"][f])
        ax2.plot(range(1, 7), ev, "o-", ms=3, lw=0.8, label=f.replace("fold_hold_", ""))
    ax2.axhline(1 / 0.12 ** 2, color="#b2182b", lw=0.9)
    ax2.text(4.1, 1 / 0.12 ** 2 * 1.4, "prior precision 1/0.12²", fontsize=7, color="#b2182b")
    ax2.set_yscale("log")
    ax2.set_xlabel("FIM eigen-combination (sorted)")
    ax2.set_ylabel("eigenvalue [1/log-mult²] (log axis)")
    n_above = FIM["n_combinations_above_prior_precision"]
    ax2.set_title(f"FIM at realized floor: combinations clearing prior = {set(n_above.values())}", fontsize=8.5)
    ax2.legend(fontsize=6.5, frameon=False)
    stamp(fig, "identifiability: strain energy + FIM at realized discrepancy floor")
    fig.savefig(FIG / "fig07_identifiability.png", bbox_inches="tight")
    plt.close(fig)


def fig08():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 3.8))
    xs = np.arange(len(REAL_FOLDS))
    for i, cid in enumerate(PHYSICAL):
        for sd, alpha in [(1.5, 0.35), (3.0, 0.6), (6.0, 1.0)]:
            vals = [AC["per_fold_loss_ln_amp_rms"][f][cid][f"{sd:g}dB"]["mean"] for f in REAL_FOLDS]
            ax1.plot(xs + (i - 2) * 0.12, vals, "o" if sd == 6.0 else ".", ms=4 if sd == 6.0 else 2.5,
                     color=COL[cid], alpha=alpha, lw=0)
        ax1.text(xs[-1] + (i - 2) * 0.12, AC["per_fold_loss_ln_amp_rms"][REAL_FOLDS[-1]][cid]["6dB"]["mean"],
                 " " + SHORT[cid], fontsize=6.5, color=COL[cid])
    ax1.set_xticks(xs)
    ax1.set_xticklabels([f.replace("fold_hold_", "") for f in REAL_FOLDS], fontsize=7)
    ax1.set_ylabel("acoustic centered-shape loss [ln-amplitude RMS, linear]")
    ax1.set_title("Acoustic robustness arm: mean loss under 1.5 (faint) / 3 / 6 dB (solid) forcing color",
                  fontsize=8.5)
    # tap-vs-acoustic rank agreement
    taps, acs = [], []
    for f in REAL_FOLDS:
        tr = {c: FS["per_fold"][f][c]["held_out_loss_percent"] for c in PHYSICAL}
        ar = {c: AC["per_fold_loss_ln_amp_rms"][f][c]["6dB"]["mean"] for c in PHYSICAL}
        to = sorted(PHYSICAL, key=lambda c: tr[c])
        ao = sorted(PHYSICAL, key=lambda c: ar[c])
        taps.append([to.index(c) + 1 for c in PHYSICAL])
        acs.append([ao.index(c) + 1 for c in PHYSICAL])
    for j, cid in enumerate(PHYSICAL):
        ax2.plot([t[j] for t in taps], [a[j] for a in acs], "o", ms=5, color=COL[cid], alpha=0.75)
        ax2.annotate(SHORT[cid], (taps[-1][j], acs[-1][j]), fontsize=6.5, xytext=(3, 3),
                     textcoords="offset points", color=COL[cid])
    ax2.plot([1, 5], [1, 5], color="#bbbbbb", lw=0.7, ls=":")
    ax2.set_xlabel("tap-feature rank (per fold)")
    ax2.set_ylabel("acoustic 6 dB rank (per fold)")
    ax2.set_title("Tap vs acoustic rank agreement (5 folds; diagonal = agree)", fontsize=8.5)
    stamp(fig, "repeated-source pseudo-transmissibility (never FRF/transmissibility)")
    fig.savefig(FIG / "fig08_acoustic.png", bbox_inches="tight")
    plt.close(fig)


def fig09():
    upd = ["B1", "B2", "M1_feet_boundary", "M2_shield_connectivity"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 3.8))
    for cid in upd:
        allr = []
        for f in REAL_FOLDS:
            allr.append(DR["ratios_fold_over_allfamilies_sd"][cid][f])
        allr = np.array(allr)
        ax1.plot(range(6), allr.T, ".", ms=3, color=COL[cid], alpha=0.5)
        ax1.plot(range(6), allr.mean(axis=0), "o-", ms=4, lw=1, color=COL[cid])
        ax1.text(5.1, allr.mean(axis=0)[-1], SHORT[cid], fontsize=7, color=COL[cid])
    ax1.axhline(1.0, color="#b2182b", lw=0.8)
    ax1.text(0.05, 1.01, "ratio 1 = no narrowing when a family is removed", fontsize=7, color="#b2182b")
    ax1.set_xticks(range(6))
    ax1.set_xticklabels([g.replace("K_", "") for g in fem.COMMON], fontsize=6.5, rotation=30)
    ax1.set_ylabel("posterior SD ratio: fold / all-families (linear)")
    ax1.set_title(f"Data-removal widening · worst {DR['worst_narrowing_ratio']}\n({DR['worst_case']})", fontsize=8)
    for cid in [c for c in upd]:
        gaps = [GAP["gap_percent_at_calibration_point"][cid][f] for f in REAL_FOLDS]
        ax2.plot(range(len(REAL_FOLDS)), gaps, "o-", ms=4, lw=0.9, color=COL[cid])
        ax2.text(len(REAL_FOLDS) - 0.9, gaps[-1], SHORT[cid], fontsize=7, color=COL[cid])
    for cid, sc in GAP["stratified_draw_confirmations"].items():
        if sc.get("draw_gaps_percent"):
            ax2.plot(np.full(len(sc["draw_gaps_percent"]), len(REAL_FOLDS) - 0.5),
                     sc["draw_gaps_percent"], "x", ms=4, color=COL[cid], alpha=0.6)
    ax2.set_xticks(range(len(REAL_FOLDS)))
    ax2.set_xticklabels([f.replace("fold_hold_", "") for f in REAL_FOLDS], fontsize=7)
    ax2.set_ylabel("reduced→exact feature gap [%] (linear)")
    ax2.set_title(f"Reduced→exact gap (x = finalist draws)\nordering preserved: {GAP['ordering_preserved_under_exact']}", fontsize=8)
    stamp(fig)
    fig.savefig(FIG / "fig09_widening_gap.png", bbox_inches="tight")
    plt.close(fig)


def fig10():
    fig, axes = plt.subplots(len(fem.FAMILIES), 1, figsize=(8.5, 10.5), sharex=True)
    w_all = WEI["loss_tempered_plausibility_weights"]
    for ax, fam in zip(axes, fem.FAMILIES):
        fold = f"fold_hold_{fam}"
        w = w_all[fold]
        paths = [p for p, (_r, _e, f2) in fem.TAP_PATHS.items() if f2 == fam]
        y = 0
        yt, yl = [], []
        n_missed = sum(FS["per_fold"][fold][c]["missed_features"] * w[c] for c in PHYSICAL)
        n_extra = sum(FS["per_fold"][fold][c]["extra_features"] * w[c] for c in PHYSICAL)
        for p in paths:
            obs = OBS[p]
            ax.plot(obs, np.full(obs.size, y), "|", ms=11, color="black", mew=1.6)
            for cid in PHYSICAL:
                pred = np.array(EXF[cid][fold].get(p, []))
                if pred.size and w[cid] > 1e-4:
                    ax.plot(pred, np.full(pred.size, y - 0.35), "|", ms=4 + 10 * w[cid],
                            color=COL[cid], mew=0.8 + 2.0 * w[cid], alpha=0.4 + 0.6 * w[cid])
            for o in obs:
                dmin = min([fem.directional_distance(float(o), np.array(EXF[c][fold].get(p, [])))
                            for c in PHYSICAL])
                if dmin > 5.0:
                    ax.plot(o, y + 0.28, "v", ms=4, color="#b2182b")
            yt.append(y - 0.2)
            yl.append(p.replace("__", "→"))
            y -= 1.0
        ax.set_yticks(yt)
        ax.set_yticklabels(yl, fontsize=7)
        ax.set_xscale("log")
        ax.set_xlim(5, 90)
        ax.set_title(f"{fam}: weight-scaled ensemble features (tick size ∝ weight) · weighted "
                     f"missed {n_missed:.1f} / extra {n_extra:.1f}", fontsize=8, loc="left")
    axes[0].text(5.2, 0.5, "black = observed; ▼ = missed by every physical model (>5%); tick size/opacity ∝ "
                           "loss-tempered weight", fontsize=7.5)
    axes[-1].set_xlabel("frequency [Hz] (log axis)")
    fig.suptitle("Model-averaged condition-scoped feature predictions with missed/extra detail", fontsize=10)
    stamp(fig, "weights are plausibility weights, not truth probabilities")
    fig.savefig(FIG / "fig10_model_average.png", bbox_inches="tight")
    plt.close(fig)


def main() -> int:
    for f in [fig01, fig02, fig03, fig04, fig05, fig06, fig07, fig08, fig09, fig10]:
        f()
        print(f"[figs] {f.__name__} done", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
