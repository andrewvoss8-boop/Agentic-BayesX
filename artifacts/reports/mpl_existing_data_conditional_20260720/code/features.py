#!/usr/bin/env python3
"""FEATURES stage: observed response-only tap transfer features + empirical floors.

Reuses the frozen predecessor tap processing EXACTLY (window/guard/detrend/grid/prominence/separation and the
symmetric capped feature distance), independently re-implemented and cross-checked. Computes:
  1. observed features per registered tap path (registered-hit average),
  2. registered-hit bootstrap feature sets (fresh seed 20260720, >=400 resamples),
  3. the global empirical uncertainty q95 (fresh recompute; compared to the inherited constant 0.7171801071%),
  4. per-fold discrepancy floor tau_fold = max(0.7171801071%, fold_q95) from TRAINING-family hits only.

No FEM solve, no model score, no sampler. Compute-light. Writes out/features/*.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.signal import find_peaks

WS = Path(__file__).resolve().parents[1]
REPO = WS.parents[2]
RAW = REPO / "MPL test stand" / "FEM" / "test_data"
PRED = REPO / "artifacts" / "reports" / "mpl_agentic_remodel_bayes_20260720"
CFG = json.loads((PRED / "precheck_config.json").read_text())
INHERITED_FLOOR = 0.7171801071  # global Stage-0 empirical q95 [%], hard minimum
SEED = 20260720
N_RESAMPLES = int(CFG["n_resamples"])
BAND = tuple(CFG["bands_hz"]["primary"])
OUT = WS / "out" / "features"
OUT.mkdir(parents=True, exist_ok=True)

# Registered tap paths (frozen observable; onsets/events copied from the frozen predecessor stage0).
TAP = {
    "interface__interface": dict(file="unloaded top.csv", onsets=[11.4, 20.4], family="interface"),
    "interface__engine": dict(file="unloaded top.csv", onsets=[42.2, 46.4, 50.9], family="interface"),
    "interface__shield": dict(file="unloaded top.csv", onsets=[61.9, 66.4, 70.5], family="interface"),
    "interface__top_left": dict(file="unloaded top.csv", onsets=[82.9, 86.6, 91.7], family="interface"),
    "shield__interface": dict(file="shield tap.csv", onsets=[9.1, 12.8, 16.4], family="shield_mid"),
    "shield__shield": dict(file="shield tap.csv", onsets=[24.2, 27.6, 31.0], family="shield_mid"),
    "shield__engine": dict(file="shield tap.csv", onsets=[54.7, 57.5, 62.0], family="shield_mid"),
    "shield__top_left": dict(file="shield tap.csv", onsets=[74.3, 77.6, 81.4], family="shield_mid"),
    "top_left__interface": dict(file="top left beam tap.csv", onsets=[9.5, 12.9, 16.7], family="top_left"),
    "top_left__shield": dict(file="top left beam tap.csv", onsets=[23.3, 25.6, 28.8], family="top_left"),
    "top_left__engine": dict(file="top left beam tap.csv", onsets=[34.3, 37.2, 40.6], family="top_left"),
    "top_left__top_left": dict(file="top left beam tap.csv", onsets=[74.4, 80.8, 87.4], family="top_left"),
    "box_left__engine": dict(file="top left avi foot tap and acoustic.csv", onsets=[4.8, 8.3, 13.4], family="box"),
    "box_right__engine": dict(file="top right avi foot tap and acoustic.csv", onsets=[4.8, 8.7, 13.0], family="box"),
    "valve__engine": dict(file="valve tap (engine mount) and acoustic.csv", onsets=[8.8, 12.4, 16.6], family="valve"),
}
ALL_EVENTS = {
    "unloaded top.csv": [11.4, 20.4, 24.6, 42.2, 46.4, 50.9, 61.9, 66.4, 70.5, 82.9, 86.6, 91.7, 102.9, 106.0, 109.2],
    "shield tap.csv": [9.1, 12.8, 16.4, 24.2, 27.6, 31.0, 39.4, 41.7, 45.8, 54.7, 57.5, 62.0, 74.3, 77.6, 81.4],
    "top left beam tap.csv": [9.5, 12.9, 16.7, 23.3, 25.6, 28.8, 34.3, 37.2, 40.6, 47.1, 61.4, 74.4, 80.8, 87.4],
    "top left avi foot tap and acoustic.csv": [4.8, 8.3, 13.4],
    "top right avi foot tap and acoustic.csv": [4.8, 8.7, 13.0],
    "valve tap (engine mount) and acoustic.csv": [8.8, 12.4, 16.6],
}


def read_accel(name: str) -> np.ndarray:
    return pd.read_csv(RAW / name, usecols=[0, 1]).to_numpy(dtype=float)[:, 1]


def tap_spectra(name: str, onsets: list[float]) -> tuple[np.ndarray, list[np.ndarray]]:
    accel = read_accel(name)
    t = CFG["tap"]
    fs = t["sample_rate_hz"]
    nfft = int(round(t["window_s"] * fs))
    freqs = np.fft.rfftfreq(nfft, 1.0 / fs)
    events = ALL_EVENTS[name]
    spectra: list[np.ndarray] = []
    for onset in onsets:
        later = [e for e in events if e > onset]
        stop = onset + t["window_s"]
        if later:
            stop = min(stop, min(later) - t["next_event_guard_s"])
        if stop - onset < t["minimum_window_s"]:
            continue
        seg = accel[int(round(onset * fs)): int(round(stop * fs))]
        if seg.size < int(t["minimum_window_s"] * fs):
            continue
        if float(np.max(np.abs(seg))) > t["saturation_reject_ms2"]:
            continue
        seg = seg - np.mean(seg)
        spectra.append(np.abs(np.fft.rfft(seg * np.hanning(seg.size), n=nfft)))
    if not spectra:
        raise RuntimeError(f"no usable tap windows for {name} {onsets}")
    return freqs, spectra


def extract_peaks(freqs: np.ndarray, amp: np.ndarray) -> np.ndarray:
    mask = (freqs >= BAND[0]) & (freqs <= BAND[1])
    f, y = freqs[mask], amp[mask]
    if y.size < 3 or not np.isfinite(y).all() or float(np.max(y)) <= 0.0:
        return np.array([], dtype=float)
    y = y / np.max(y)
    df = float(np.median(np.diff(f)))
    dist = max(1, int(round(CFG["tap"]["minimum_peak_separation_hz"] / df)))
    idx, _ = find_peaks(y, prominence=CFG["tap"]["peak_prominence_fraction"], distance=dist)
    return f[idx]


def feature_distance(a: np.ndarray, b: np.ndarray) -> float:
    cap = float(CFG["distance"]["relative_error_cap_percent"])
    if a.size == 0 and b.size == 0:
        return 0.0
    if a.size == 0 or b.size == 0:
        return float(CFG["distance"]["empty_set_cost_percent"])
    ab = [min(cap, 100.0 * float(np.min(np.abs(b - v))) / max(float(v), 1e-9)) for v in a]
    ba = [min(cap, 100.0 * float(np.min(np.abs(a - v))) / max(float(v), 1e-9)) for v in b]
    return 0.5 * (float(np.mean(ab)) + float(np.mean(ba)))


def family_mean(values: dict[str, float], families: list[str]) -> float:
    grp: dict[str, list[float]] = {}
    for key, val in values.items():
        fam = TAP[key]["family"]
        if fam in families:
            grp.setdefault(fam, []).append(val)
    return float(np.mean([np.mean(v) for v in grp.values()]))


REPLICATION_SEEDS = [20260721, 20260722]


def bootstrap_sets(cache: dict, seed: int) -> dict[str, list[np.ndarray]]:
    rng = np.random.default_rng(seed)
    out: dict[str, list[np.ndarray]] = {}
    for key, cond in TAP.items():
        freqs, spectra = cache[f"{cond['file']}::{cond['onsets']}"]
        samples = []
        for _ in range(N_RESAMPLES):
            chosen = rng.integers(0, len(spectra), size=len(spectra))
            samples.append(extract_peaks(freqs, np.mean([spectra[i] for i in chosen], axis=0)))
        out[key] = samples
    return out


def main() -> int:
    observed: dict[str, np.ndarray] = {}
    cache: dict[str, tuple[np.ndarray, list[np.ndarray]]] = {}
    for key, cond in TAP.items():
        ck = f"{cond['file']}::{cond['onsets']}"
        if ck not in cache:
            cache[ck] = tap_spectra(cond["file"], cond["onsets"])
        freqs, spectra = cache[ck]
        observed[key] = extract_peaks(freqs, np.mean(spectra, axis=0))
    boot = bootstrap_sets(cache, SEED)

    all_families = ["interface", "shield_mid", "top_left", "box", "valve"]
    # global uncertainty q95 (fresh recompute; equal-family aggregate of observed-vs-bootstrap distance)
    global_samples = []
    for i in range(N_RESAMPLES):
        per = {k: feature_distance(observed[k], boot[k][i]) for k in observed}
        global_samples.append(family_mean(per, all_families))
    global_q95 = float(np.quantile(global_samples, 0.95))

    # per-fold tau: training families = all-but-held; fold_q95 over training families only
    floors = {}
    for held in all_families:
        train = [f for f in all_families if f != held]
        fold_samples = []
        for i in range(N_RESAMPLES):
            per = {k: feature_distance(observed[k], boot[k][i]) for k in observed if TAP[k]["family"] in train}
            fold_samples.append(family_mean(per, train))
        fold_q95 = float(np.quantile(fold_samples, 0.95))
        floors[f"fold_hold_{held}"] = {
            "held_family": held, "train_families": train,
            "fold_q95_percent": fold_q95,
            "tau_fold_percent": max(INHERITED_FLOOR, fold_q95),
            "floor_binding": fold_q95 <= INHERITED_FLOOR,
        }

    (OUT / "observed_features.json").write_text(json.dumps({
        "band_hz": list(BAND),
        "n_resamples": N_RESAMPLES,
        "seed": SEED,
        "observed_features_hz": {k: [round(float(x), 4) for x in v] for k, v in observed.items()},
        "observed_feature_counts": {k: int(v.size) for k, v in observed.items()},
        "families": {k: TAP[k]["family"] for k in TAP},
    }, indent=2) + "\n")

    (OUT / "discrepancy_floor.json").write_text(json.dumps({
        "inherited_global_floor_percent": INHERITED_FLOOR,
        "fresh_global_q95_percent": global_q95,
        "fresh_vs_inherited_note": "fresh recompute is an independent sanity comparison, NOT a bit-match; predecessor consumed its RNG in a different order. The inherited constant is the hard minimum used everywhere.",
        "tau_fold_percent": {f: v["tau_fold_percent"] for f, v in floors.items()},
        "per_fold": floors,
        "required_sensitivity_multipliers": [1, 2, 4],
    }, indent=2) + "\n")

    # persist FULL bootstrap feature sets (headline + replication seeds) for paired scoring/checking
    arrays = {}
    for seed in [SEED] + REPLICATION_SEEDS:
        b = boot if seed == SEED else bootstrap_sets(cache, seed)
        for k, samples in b.items():
            arrays[f"s{seed}__{k}__vals"] = np.concatenate([s for s in samples]) if any(s.size for s in samples) else np.array([])
            arrays[f"s{seed}__{k}__lens"] = np.array([s.size for s in samples], dtype=np.int32)
    np.savez_compressed(OUT / "bootstrap_features.npz", **arrays)
    print(json.dumps({
        "global_q95_fresh": round(global_q95, 6),
        "inherited_floor": INHERITED_FLOOR,
        "observed_counts": {k: int(v.size) for k, v in observed.items()},
        "tau_fold": {f: round(v["tau_fold_percent"], 6) for f, v in floors.items()},
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
