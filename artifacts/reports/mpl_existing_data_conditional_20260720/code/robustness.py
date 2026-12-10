#!/usr/bin/env python3
"""ROBUSTNESS stage: acoustic centered-shape arm (1.5/3/6 dB) + mandatory sensitivity axes.

Acoustic: repeated-source pseudo-transmissibility (centered log spectral shape) — never called
transmissibility or FRF. Frozen predecessor processing: 8 s Hann Welch frames, 50% overlap, constant detrend,
0.125 Hz grid, 5-90 Hz, within-record mean-log centering; block bootstrap; smooth forcing-color nuisance at
1.5/3/6 dB (6 dB required). Scored per fold at each class's calibrated exact point; supports/contradicts the
tap ordering; can NEVER rescue a failed tap result.

Sensitivity axes (D3-frozen settings): tau x1/x2/x4 (particle reweighting), prior log-SD 0.06/0.12/0.24
(prior reweighting), damping 1/3/5% (feature re-extraction from exact modal data), peak prominence/separation
low/nominal/high, band 5-90 vs 5-35 Hz, 0.4 vs local 0.2 Hz grid near selected features.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.signal import periodogram

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fem  # noqa: E402
from tmcmc import FOLDS, SEEDS, tau_for  # noqa: E402

WS = fem.WS
RAW = fem.REPO / "MPL test stand" / "FEM" / "test_data"
CK = WS / "checkpoints"
OUTR = WS / "out" / "robustness"
OUTS = WS / "out" / "sensitivity"
OUTR.mkdir(parents=True, exist_ok=True)
OUTS.mkdir(parents=True, exist_ok=True)
CFG = fem.CFG
OBS = {k: np.array(v, dtype=float) for k, v in
       json.loads((WS / "out" / "features" / "observed_features.json").read_text())["observed_features_hz"].items()}
PHYSICAL = ["B0", "B1", "B2", "M1_feet_boundary", "M2_shield_connectivity"]
ALL_MODELS = PHYSICAL + ["N1_shield_t_half", "N2_missing_white_box", "N3_missing_valve_assembly"]
REAL_FOLDS = [f for f in FOLDS if f != "all_families"]

ACOUSTIC = {  # record -> (file, response location key, analysis window s, family)
    "interface": ("acoustic unloaded top.csv", "interface", (14.0, 76.0), "interface"),
    "shield_mid": ("shield acoustic.csv", "shield_mid", (11.0, 71.0), "shield_mid"),
    "top_left": ("top left beam acoustic.csv", "top_left", (12.0, 47.0), "top_left"),
    "box_left": ("top left avi foot tap and acoustic.csv", "box", (19.0, 72.0), "box"),
    "box_right": ("top right avi foot tap and acoustic.csv", "box", (19.0, 64.0), "box"),
    "valve": ("valve tap (engine mount) and acoustic.csv", "valve", (29.0, 80.0), "valve"),
}
AGRID = np.arange(fem.BAND[0], fem.BAND[1] + 0.0625, 0.125)


def acoustic_frames(name: str, window: tuple[float, float]):
    v = pd.read_csv(RAW / name, usecols=[0, 1]).to_numpy(dtype=float)
    t, a = v[:, 0], v[:, 1]
    fs = CFG["acoustic"]["sample_rate_hz"]
    seg = a[(t >= window[0]) & (t <= window[1])]
    nper = int(round(CFG["acoustic"]["welch_frame_s"] * fs))
    step = int(round(nper * (1.0 - CFG["acoustic"]["overlap_fraction"])))
    frames = []
    freqs = None
    for s in range(0, seg.size - nper + 1, step):
        f, psd = periodogram(seg[s:s + nper], fs=fs, window="hann", detrend="constant", scaling="density")
        freqs = f
        frames.append(psd)
    return freqs, frames


def centered_log(amp: np.ndarray) -> np.ndarray:
    v = np.log(np.maximum(amp, 1e-30))
    return v - np.mean(v)


def smooth_noise(rng, n: int, sd_db: float) -> np.ndarray:
    anchors = 12
    vals = rng.normal(0.0, sd_db / 8.685889638, size=anchors)
    nz = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, anchors), vals)
    return nz - np.mean(nz)


def exact_md(cid: str, fold: str) -> dict[str, np.ndarray]:
    p = CK / (f"exact_{cid}__nominal.npz" if cid == "B0" else f"exact_{cid}__{fold}.npz")
    d = np.load(p)
    return {"freqs": d["freqs"], "phi_loc": d["phi_loc"], "acoustic_force": d["acoustic_force"],
            "theta": d["theta"]}


def main() -> int:
    # ---- observed acoustic shapes + block bootstrap ----
    obs_shape, boots = {}, {}
    rng = np.random.default_rng(20260720)
    for key, (fname, _loc, win, _fam) in ACOUSTIC.items():
        freqs, frames = acoustic_frames(fname, win)
        mask = (freqs >= fem.BAND[0]) & (freqs <= fem.BAND[1])
        obs_shape[key] = centered_log(np.sqrt(np.mean(frames, axis=0)[mask]))
        n = len(frames)
        bs = []
        for _ in range(400):
            chosen: list[int] = []
            while len(chosen) < n:
                s = int(rng.integers(0, n))
                chosen.extend([s, (s + 1) % n])
            bs.append(centered_log(np.sqrt(np.mean([frames[i] for i in chosen[:n]], axis=0)[mask])))
        boots[key] = bs
    ng = obs_shape["interface"].size

    # ---- per fold/model acoustic centered-shape loss under forcing color ----
    acoustic_loss = {}
    flip = {}
    for fold in REAL_FOLDS:
        fam = fold.replace("fold_hold_", "")
        keys = [k for k, (_f, _l, _w, f2) in ACOUSTIC.items() if f2 == fam]
        acoustic_loss[fold] = {}
        model_curves = {}
        for cid in ALL_MODELS:
            md = exact_md(cid, fold)
            per_key = {}
            for k in keys:
                loc = ACOUSTIC[k][1]
                curve = centered_log(fem.modal_curve(md, loc, None, AGRID, acoustic=True))
                per_key[k] = curve
            model_curves[cid] = per_key
            losses = {}
            for sd in [1.5, 3.0, 6.0]:
                rloc = np.random.default_rng(int(20260720 + sd * 10))
                vals = []
                for i in range(400):
                    v = [float(np.sqrt(np.mean((boots[k][i] + smooth_noise(rloc, ng, sd)
                                                - per_key[k]) ** 2))) for k in keys]
                    vals.append(float(np.mean(v)))
                losses[f"{sd:g}dB"] = {"mean": round(float(np.mean(vals)), 5),
                                     "q95": round(float(np.quantile(vals, 0.95)), 5)}
            acoustic_loss[fold][cid] = losses
        # 6 dB direction-flip fraction between the top-2 tap-ordered physical classes (filled by finalize
        # using tap scores; here store pairwise flip fractions for all physical pairs)
        rloc = np.random.default_rng(999)
        flips = {}
        for i, a in enumerate(PHYSICAL):
            for b in PHYSICAL[i + 1:]:
                cnt = 0
                for j in range(400):
                    nzs = {k: smooth_noise(rloc, ng, 6.0) for k in keys}
                    la = np.mean([np.sqrt(np.mean((boots[k][j] + nzs[k] - model_curves[a][k]) ** 2))
                                  for k in keys])
                    lb = np.mean([np.sqrt(np.mean((boots[k][j] + nzs[k] - model_curves[b][k]) ** 2))
                                  for k in keys])
                    base = (acoustic_loss[fold][a]["6dB"]["mean"] <= acoustic_loss[fold][b]["6dB"]["mean"])
                    if (la <= lb) != base:
                        cnt += 1
                flips[f"{a}__vs__{b}"] = round(cnt / 400.0, 4)
        flip[fold] = flips

    (OUTR / "acoustic_robustness.json").write_text(json.dumps({
        "quantity": "repeated-source pseudo-transmissibility centered log shape (NOT transmissibility/FRF)",
        "per_fold_loss_ln_amp_rms": acoustic_loss,
        "pairwise_6db_flip_fraction": flip,
        "forcing_color_sd_db": [1.5, 3.0, 6.0], "required_arm_db": 6.0,
        "role": "supports or contradicts the tap-feature ordering; cannot rescue a failed tap result",
    }, indent=2) + "\n")
    print("[robust] acoustic done", flush=True)

    # ---- sensitivity axes ----
    fs = json.loads((WS / "out" / "scores" / "fold_scores.json").read_text())["per_fold"]
    sens: dict = {}
    # (1) tau + prior reweighting: posterior-median shifts via importance reweighting
    for label, kind, val in [("tau_x2", "tau", 2.0), ("tau_x4", "tau", 4.0),
                             ("prior_sd_0.06", "prior", 0.06), ("prior_sd_0.24", "prior", 0.24)]:
        shifts = {}
        for cid in ["B1", "B2", "M1_feet_boundary", "M2_shield_connectivity"]:
            mx = 0.0
            for fold in REAL_FOLDS:
                th, ls = [], []
                for s in SEEDS:
                    dd = np.load(CK / "tmcmc" / f"{cid}__{fold}__s{s}.npz")
                    th.append(dd["theta"])
                    ls.append(dd["loss"])
                th, ls = np.vstack(th), np.concatenate(ls)
                tau = tau_for(fold)
                if kind == "tau":
                    lw = -ls ** 2 / (2 * (val * tau) ** 2) + ls ** 2 / (2 * tau ** 2)
                else:
                    lw = (-0.5 * np.sum(th ** 2, 1) / val ** 2) - (-0.5 * np.sum(th ** 2, 1) / 0.12 ** 2)
                w = np.exp(lw - lw.max())
                w = w / w.sum()
                med0 = np.median(th, axis=0)
                idx = np.argsort(th, axis=0)
                medw = np.array([np.interp(0.5, np.cumsum(w[idx[:, j]]), th[idx[:, j], j])
                                 for j in range(6)])
                mx = max(mx, float(np.max(np.abs(medw - med0))))
            shifts[cid] = round(mx, 4)
        sens[label] = {"max_posterior_median_shift_log_mult": shifts,
                       "method": "importance reweighting on stored particle losses (documented approximation)"}
    # (2) damping 1%/5%: held-out loss shift at calibrated exact points
    for z, lab in [(0.01, "damping_1pct"), (0.05, "damping_5pct")]:
        d_shift = {}
        for cid in ALL_MODELS:
            vals = []
            for fold in REAL_FOLDS:
                fam = fold.replace("fold_hold_", "")
                md = exact_md(cid, fold)
                hp = [p for p, (_r, _e, f2) in fem.TAP_PATHS.items() if f2 == fam]
                feats = {p: fem.extract_peaks(fem.FGRID, fem.modal_curve(
                    md, fem.TAP_PATHS[p][0], fem.TAP_PATHS[p][1], fem.FGRID, zeta=z)) for p in hp}
                loss = fem.family_loss({p: OBS[p] for p in hp}, feats, [fam])
                vals.append(loss - fs[fold][cid]["held_out_loss_percent"])
            d_shift[cid] = {"mean_shift_percent": round(float(np.mean(vals)), 5),
                            "max_abs_shift_percent": round(float(np.max(np.abs(vals))), 5)}
        sens[lab] = d_shift
    # (3) peak extraction settings low/high (observed AND model re-extracted)
    from features import TAP, ALL_EVENTS, tap_spectra  # noqa: E402
    for prom, sep, lab in [(0.06, 1.2, "peaks_low"), (0.10, 1.8, "peaks_high")]:
        obs2 = {}
        cache = {}
        for key, cond in TAP.items():
            ckk = f"{cond['file']}::{cond['onsets']}"
            if ckk not in cache:
                cache[ckk] = tap_spectra(cond["file"], cond["onsets"])
            fq, spectra = cache[ckk]
            obs2[key] = fem.extract_peaks(fq, np.mean(spectra, axis=0), prominence=prom, separation_hz=sep)
        shifts = {}
        for cid in ALL_MODELS:
            vals = []
            for fold in REAL_FOLDS:
                fam = fold.replace("fold_hold_", "")
                md = exact_md(cid, fold)
                hp = [p for p, (_r, _e, f2) in fem.TAP_PATHS.items() if f2 == fam]
                feats = {p: fem.extract_peaks(fem.FGRID, fem.modal_curve(
                    md, fem.TAP_PATHS[p][0], fem.TAP_PATHS[p][1], fem.FGRID),
                    prominence=prom, separation_hz=sep) for p in hp}
                loss = fem.family_loss({p: obs2[p] for p in hp}, feats, [fam])
                vals.append(loss - fs[fold][cid]["held_out_loss_percent"])
            shifts[cid] = {"mean_shift_percent": round(float(np.mean(vals)), 5),
                           "max_abs_shift_percent": round(float(np.max(np.abs(vals))), 5)}
        sens[lab] = shifts
    # (4) 5-35 Hz diagnostic band
    band35 = (5.0, 35.0)
    shifts = {}
    for cid in ALL_MODELS:
        vals = []
        for fold in REAL_FOLDS:
            fam = fold.replace("fold_hold_", "")
            md = exact_md(cid, fold)
            hp = [p for p, (_r, _e, f2) in fem.TAP_PATHS.items() if f2 == fam]
            feats = {p: fem.extract_peaks(fem.FGRID, fem.modal_curve(
                md, fem.TAP_PATHS[p][0], fem.TAP_PATHS[p][1], fem.FGRID), band=band35) for p in hp}
            o35 = {p: OBS[p][(OBS[p] >= band35[0]) & (OBS[p] <= band35[1])] for p in hp}
            vals.append(fem.family_loss(o35, feats, [fam]))
        shifts[cid] = round(float(np.mean(vals)), 5)
    sens["band_5_35_mean_held_loss"] = shifts
    # (5) grid 0.2 Hz local refinement at calibrated points
    fg2 = np.arange(0.2, fem.BAND[1] + 0.1, 0.2)
    gshift = {}
    for cid in ALL_MODELS:
        mx = 0.0
        loss_shift = []
        for fold in REAL_FOLDS:
            fam = fold.replace("fold_hold_", "")
            md = exact_md(cid, fold)
            hp = [p for p, (_r, _e, f2) in fem.TAP_PATHS.items() if f2 == fam]
            feats04, feats02 = {}, {}
            for p in hp:
                c04 = fem.modal_curve(md, fem.TAP_PATHS[p][0], fem.TAP_PATHS[p][1], fem.FGRID)
                c02 = fem.modal_curve(md, fem.TAP_PATHS[p][0], fem.TAP_PATHS[p][1], fg2)
                feats04[p] = fem.extract_peaks(fem.FGRID, c04)
                feats02[p] = fem.extract_peaks(fg2, c02)
                if feats04[p].size and feats02[p].size:
                    for v in feats04[p]:
                        mx = max(mx, float(np.min(np.abs(feats02[p] - v))))
            l04 = fem.family_loss({p: OBS[p] for p in hp}, feats04, [fam])
            l02 = fem.family_loss({p: OBS[p] for p in hp}, feats02, [fam])
            loss_shift.append(l02 - l04)
        gshift[cid] = {"max_feature_shift_hz": round(mx, 4),
                       "max_abs_loss_shift_percent": round(float(np.max(np.abs(loss_shift))), 5)}
    sens["grid_0p2_refinement"] = gshift

    (OUTS / "sensitivity.json").write_text(json.dumps({
        "axes": ["tau x1/x2/x4", "prior log-SD 0.06/0.12/0.24", "damping 1/3/5%",
                 "peak prominence/separation low/nominal/high", "band 5-90 vs 5-35",
                 "grid 0.4 vs 0.2 Hz", "acoustic 1.5/3/6 dB (out/robustness)",
                 "menu/equal-weight (out/scores/weights.json)"],
        "results": sens,
    }, indent=2) + "\n")
    print("[robust] sensitivity done", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
