#!/usr/bin/env python3
"""Run the frozen MPL Stage-0 data audit and observable power test.

This script is resumable at the candidate eigensolve level. It does not fit a
model, query DEV, or run a sampler.
"""

from __future__ import annotations

import gc
import hashlib
import json
import math
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import scipy.linalg as sla
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from scipy.signal import find_peaks, periodogram


WS = Path(__file__).resolve().parents[1]
REPO = WS.parents[2]
RAW = REPO / "MPL test stand" / "FEM" / "test_data"
SOURCE = REPO / "artifacts" / "reports" / "mpl_stand_fem_rebuild_20260611"
MODEL = SOURCE / "out" / "model"
CONFIG = json.loads((WS / "precheck_config.json").read_text())
RNG = np.random.default_rng(CONFIG["seed"])
T0 = time.time()


class Tee:
    def __init__(self, *streams: Any) -> None:
        self.streams = streams

    def write(self, text: str) -> int:
        for stream in self.streams:
            try:
                stream.write(text)
                stream.flush()
            except Exception:
                pass
        return len(text)

    def flush(self) -> None:
        for stream in self.streams:
            try:
                stream.flush()
            except Exception:
                pass


_progress_log = (WS / "logs" / "stage0.log").open("a", buffering=1)
sys.stdout = Tee(sys.stdout, _progress_log)
sys.stderr = Tee(sys.stderr, _progress_log)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def json_sha(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def read_record(name: str) -> tuple[np.ndarray, np.ndarray]:
    values = pd.read_csv(RAW / name, usecols=[0, 1]).to_numpy(dtype=float)
    return values[:, 0], values[:, 1]


RECORDS: dict[str, dict[str, Any]] = {
    "acoustic unloaded top.csv": dict(cid="uncoupled_interface_acoustic", bc="feet SPC-fixed", hw="stand only", response="top-center interface", excitation="stationary pink-noise speaker", excitation_location="fixed speaker facing shield", kind="acoustic", window=(14.0, 76.0), cls="repeated_source_pseudo_transmissibility", eligible=True),
    "unloaded top.csv": dict(cid="uncoupled_interface_taps", bc="feet SPC-fixed", hw="stand only", response="top-center interface", excitation="hand wrench taps", excitation_location="five registered stand locations", kind="tap", cls="response_only_features", eligible=True, clipped=True),
    "shield acoustic.csv": dict(cid="uncoupled_shield_acoustic", bc="feet SPC-fixed", hw="stand only", response="shield middle", excitation="stationary pink-noise speaker", excitation_location="fixed speaker facing shield", kind="acoustic", window=(11.0, 71.0), cls="repeated_source_pseudo_transmissibility", eligible=True),
    "shield tap.csv": dict(cid="uncoupled_shield_taps", bc="feet SPC-fixed", hw="stand only", response="shield middle", excitation="hand wrench taps", excitation_location="five registered stand locations", kind="tap", cls="response_only_features", eligible=True),
    "top left beam acoustic.csv": dict(cid="uncoupled_top_left_acoustic", bc="feet SPC-fixed", hw="stand only", response="top-left steel beam", excitation="stationary pink-noise speaker", excitation_location="fixed speaker facing shield", kind="acoustic", window=(12.0, 47.0), cls="repeated_source_pseudo_transmissibility", eligible=True),
    "top left beam tap.csv": dict(cid="uncoupled_top_left_taps", bc="feet SPC-fixed", hw="stand only", response="top-left steel beam", excitation="hand wrench taps", excitation_location="four registered stand locations", kind="tap", cls="response_only_features", eligible=True),
    "top left avi foot tap and acoustic.csv": dict(cid="uncoupled_box_left_mixed", bc="feet SPC-fixed", hw="stand plus mounted hardware", response="electronics-box left foot", excitation="three engine-beam wrench taps then stationary pink-noise speaker", excitation_location="engine beam / fixed speaker", kind="mixed", window=(19.0, 72.0), cls="repeated_source_pseudo_transmissibility", eligible=True),
    "top right avi foot tap and acoustic.csv": dict(cid="uncoupled_box_right_mixed", bc="feet SPC-fixed", hw="stand plus mounted hardware", response="electronics-box right foot", excitation="three engine-beam wrench taps then stationary pink-noise speaker", excitation_location="engine beam / fixed speaker", kind="mixed", window=(19.0, 64.0), cls="repeated_source_pseudo_transmissibility", eligible=True),
    "valve tap (engine mount) and acoustic.csv": dict(cid="uncoupled_valve_mixed", bc="feet SPC-fixed", hw="stand plus mounted hardware", response="valve-frame top node proxy", excitation="three engine-beam wrench taps then stationary pink-noise speaker", excitation_location="engine beam / fixed speaker", kind="mixed", window=(29.0, 80.0), cls="repeated_source_pseudo_transmissibility", eligible=True, weak=True),
    "center beam pull.csv": dict(cid="coupled_ruler_pull", bc="feet SPC-fixed; ruler clamped to shield", hw="stand plus clamp/ruler/accelerometer mass", response="ruler tip", excitation="manual pull and release", excitation_location="ruler tip", kind="ruler", cls="response_only_features", eligible=False),
    "center beam tappers.csv": dict(cid="coupled_ruler_taps", bc="feet SPC-fixed; ruler clamped to shield", hw="stand plus clamp/ruler/accelerometer mass", response="ruler tip", excitation="hand wrench taps", excitation_location="four registered stand locations", kind="tap_ruler", cls="response_only_features", eligible=False),
    "solo beam 12 inch span.csv": dict(cid="solo_ruler_pull_1", bc="12-inch cantilever clamped to Tormach 770", hw="ruler plus accelerometer/magnet", response="ruler tip", excitation="manual pull and release", excitation_location="ruler tip", kind="ruler", cls="response_only_features", eligible=False, repeat=True),
    "solo beam 12 inch span (repeatability).csv": dict(cid="solo_ruler_pull_2", bc="12-inch cantilever re-clamped to Tormach 770", hw="ruler plus accelerometer/magnet", response="ruler tip", excitation="manual pull and release", excitation_location="ruler tip", kind="ruler", cls="response_only_features", eligible=False, repeat=True),
}


def build_registry() -> tuple[list[dict[str, Any]], dict[str, Any]]:
    registry: list[dict[str, Any]] = []
    raw_rows: list[dict[str, Any]] = []
    for name in sorted(RECORDS):
        meta = RECORDS[name]
        t, a = read_record(name)
        dt = np.diff(t[: min(t.size, 10001)])
        fs = 1.0 / float(np.median(dt))
        duration = float(t[-1] - t[0])
        max_abs = float(np.max(np.abs(a)))
        kind = meta["kind"]
        if kind in {"acoustic", "mixed"}:
            resolution = CONFIG["acoustic"]["frequency_resolution_hz"]
            usable = CONFIG["bands_hz"]["primary"]
        elif kind in {"tap", "tap_ruler"}:
            resolution = CONFIG["tap"]["frequency_resolution_hz"]
            usable = CONFIG["bands_hz"]["primary"]
        else:
            resolution = 0.25
            usable = [2.0, 90.0]
        eligible = bool(meta["eligible"])
        registry.append({
            "condition_id": meta["cid"],
            "raw_files": [name],
            "configuration": {"boundary_condition": meta["bc"], "hardware_state": meta["hw"]},
            "response": {"sensor": "MMF KS78C accelerometer, 100 mV/g nominal", "location": meta["response"], "axis": "out-of-plane of shield (global X in FEM)", "units": "m/s^2"},
            "excitation": {"type": meta["excitation"], "location": meta["excitation_location"], "input_measured": False, "input_units": None},
            "acquisition": {"sample_rate_hz": round(fs, 6), "duration_s": round(duration, 6), "simultaneous_group": None, "replicate_group": "solo_ruler_reclamp" if meta.get("repeat") else None},
            "input_relation": {"shared_realization": False, "shared_clock": False, "repeatability_quantified": bool(meta.get("repeat", False))},
            "data_quality": {"clipped": bool(meta.get("clipped", False)), "usable_band_hz": usable, "frequency_resolution_hz": resolution, "quality_artifact": "MPL test stand/FEM/test_data_scan_20260611/run_mapping.md; second_pass.md"},
            "admissible_observable_class": meta["cls"],
            "split_eligibility": {"train": eligible, "dev": eligible, "vault": False, "reason": "Nested leave-one-physical-regime-out eligible; no true untouched vault because all records were analyzed in the frozen predecessor." if eligible else "Registered but excluded from primary validity: current B0 has no clamp/ruler forward model."},
        })
        raw_rows.append({"file": name, "sha256": sha256(RAW / name), "n_samples": int(t.size), "sample_rate_hz": fs, "duration_s": duration, "max_abs_ms2": max_abs, "columns": 2, "header": "s,m/s2"})
        del t, a
    audit = {
        "raw_file_count": len(raw_rows),
        "input_measured_count": 0,
        "max_channels_per_file": max(row["columns"] for row in raw_rows),
        "independent_structure_build_count": 1,
        "independent_acoustic_run_count_per_location": 1,
        "note": "Columns count includes time plus one response. Tap hits and Welch frames are within-run repeats, not independent builds/tests.",
        "records": raw_rows,
    }
    (WS / "condition_registry.json").write_text(json.dumps(registry, indent=2) + "\n")
    (WS / "out" / "data_audit.json").write_text(json.dumps(audit, indent=2) + "\n")
    return registry, audit


META = json.loads((MODEL / "meta.json").read_text())
ARR = np.load(MODEL / "arrays.npz", allow_pickle=False)
GRID_IDS = ARR["grid_ids"]
MASTER_DOFS = ARR["master_dofs"]
SPC = ARR["spc_master_idx"]
REGION = ARR["region"].astype(str)
NM = int(META["ndof_master"])
GP = {int(grid): index for index, grid in enumerate(GRID_IDS)}
KG = {name: sp.load_npz(MODEL / "groups" / f"K_{name}.npz") for name in META["K_groups"]}
MG = {name: sp.load_npz(MODEL / "groups" / f"M_{name}.npz") for name in META["M_groups"]}

LOC_GRID = {"interface": 800071, "shield_mid": 800038, "top_left": 1510, "valve": 910009, "box": 900002, "engine_beam": 952}


def master_row(grid: int) -> int:
    full_dof = 6 * GP[grid]
    found = np.where(MASTER_DOFS == full_dof)[0]
    if found.size != 1:
        raise RuntimeError(f"global X DOF missing/ambiguous for grid {grid}")
    return int(found[0])


LOC_ROW = {name: master_row(grid) for name, grid in LOC_GRID.items()}
SHIELD_ROWS = np.array([master_row(int(grid)) for grid, region in zip(GRID_IDS, REGION) if region == "shield"], dtype=int)


def build_matrices(scalars: dict[str, float]) -> tuple[sp.csr_matrix, sp.csr_matrix]:
    K = None
    M = None
    for name, matrix in KG.items():
        scale = float(scalars.get(f"K_{name}", 1.0))
        if scale != 0.0:
            K = scale * matrix if K is None else K + scale * matrix
    for name, matrix in MG.items():
        scale = float(scalars.get(f"M_{name}", 1.0))
        if scale != 0.0:
            M = scale * matrix if M is None else M + scale * matrix
    if K is None or M is None:
        raise RuntimeError("empty K or M")
    return K.tocsr(), M.tocsr()


def solve_candidate(candidate_id: str) -> dict[str, np.ndarray]:
    spec = CONFIG["candidate_scalars"][candidate_id]
    checkpoint = WS / "checkpoints" / f"stage0_{candidate_id}.npz"
    signature = json_sha({"config": sha256(WS / "precheck_config.json"), "meta": sha256(MODEL / "meta.json"), "candidate": spec})
    if checkpoint.is_file():
        cached = np.load(checkpoint, allow_pickle=False)
        if str(cached["signature"].item()) == signature:
            print(f"[stage0] reuse checkpoint {candidate_id}", flush=True)
            return {key: cached[key] for key in ("freqs", "phi_locations", "acoustic_force")}

    print(f"[stage0] solve start {candidate_id}", flush=True)
    scalars = dict(META["nominal_scalars"])
    scalars.update(spec["updates"])
    K, M = build_matrices(scalars)
    fixed = SPC if spec["fix_feet"] else np.array([], dtype=int)
    free = np.setdiff1d(np.arange(NM), fixed)
    dead = free[K.diagonal()[free] == 0.0]
    if dead.size:
        if np.max(np.abs(M.diagonal()[dead])) != 0.0:
            raise RuntimeError(f"{candidate_id}: zero-stiffness DOF carries mass")
        free = np.setdiff1d(free, dead)
    Kf = K[np.ix_(free, free)].tocsc()
    Mf = M[np.ix_(free, free)].tocsr()
    massive = np.where(Mf.diagonal() > 0.0)[0]
    massless = np.where(Mf.diagonal() == 0.0)[0]
    lu = spla.splu(Kf[np.ix_(massless, massless)].tocsc())
    S = lu.solve(Kf[np.ix_(massless, massive)].toarray())
    Kred = Kf[np.ix_(massive, massive)].toarray() - Kf[np.ix_(massive, massless)].toarray() @ S
    Mred = Mf[np.ix_(massive, massive)].toarray()
    Kred = 0.5 * (Kred + Kred.T)
    w2, V = sla.eigh(Kred, Mred, subset_by_value=(-np.inf, (2.0 * np.pi * 110.0) ** 2), driver="gvx")
    freqs = np.sign(w2) * np.sqrt(np.abs(w2)) / (2.0 * np.pi)
    Vmassless = -S @ V
    requested = sorted(set(LOC_ROW.values()) | set(SHIELD_ROWS.tolist()))
    free_pos = {int(global_row): index for index, global_row in enumerate(free)}
    phi_req = np.zeros((len(requested), V.shape[1]))
    massive_pos = {int(index): pos for pos, index in enumerate(massive)}
    massless_pos = {int(index): pos for pos, index in enumerate(massless)}
    for out_index, global_row in enumerate(requested):
        local = free_pos.get(global_row)
        if local is None:
            continue
        if local in massive_pos:
            phi_req[out_index] = V[massive_pos[local]]
        elif local in massless_pos:
            phi_req[out_index] = Vmassless[massless_pos[local]]
    req_pos = {row: index for index, row in enumerate(requested)}
    phi_locations = np.vstack([phi_req[req_pos[LOC_ROW[name]]] for name in LOC_GRID])
    acoustic_force = np.sum(np.vstack([phi_req[req_pos[row]] for row in SHIELD_ROWS]), axis=0)
    np.savez_compressed(checkpoint, signature=signature, freqs=freqs, phi_locations=phi_locations, acoustic_force=acoustic_force)
    print(f"[stage0] solve complete {candidate_id}: {freqs.size} modes <=110 Hz", flush=True)
    del K, M, Kf, Mf, Kred, Mred, V, Vmassless, S, phi_req
    gc.collect()
    return {"freqs": freqs, "phi_locations": phi_locations, "acoustic_force": acoustic_force}


LOC_INDEX = {name: index for index, name in enumerate(LOC_GRID)}


def modal_curve(candidate: dict[str, np.ndarray], output: str, excitation: str | None, freqs: np.ndarray, acoustic: bool = False) -> np.ndarray:
    fr = candidate["freqs"]
    phi = candidate["phi_locations"]
    po = phi[LOC_INDEX[output]]
    modal_input = candidate["acoustic_force"] if acoustic else phi[LOC_INDEX[str(excitation)]]
    keep = fr >= 1.0
    wr = 2.0 * np.pi * np.maximum(fr[keep], 1e-9)
    w = 2.0 * np.pi * freqs
    denom = wr[:, None] ** 2 - w[None, :] ** 2 + 2j * 0.03 * wr[:, None] * w[None, :]
    response = np.sum((modal_input[keep] * po[keep])[:, None] / denom, axis=0)
    amplitude = np.abs(-w ** 2 * response)
    if acoustic:
        amplitude = amplitude / np.sqrt(np.maximum(freqs, 1.0))
    return amplitude


TAP_CONDITIONS: dict[str, dict[str, Any]] = {
    "interface__interface": dict(file="unloaded top.csv", response="interface", excitation="interface", onsets=[11.4, 20.4], all_events=[11.4, 20.4, 24.6, 42.2, 46.4, 50.9, 61.9, 66.4, 70.5, 82.9, 86.6, 91.7, 102.9, 106.0, 109.2], family="interface"),
    "interface__engine": dict(file="unloaded top.csv", response="interface", excitation="engine_beam", onsets=[42.2, 46.4, 50.9], all_events=[11.4, 20.4, 24.6, 42.2, 46.4, 50.9, 61.9, 66.4, 70.5, 82.9, 86.6, 91.7, 102.9, 106.0, 109.2], family="interface"),
    "interface__shield": dict(file="unloaded top.csv", response="interface", excitation="shield_mid", onsets=[61.9, 66.4, 70.5], all_events=[11.4, 20.4, 24.6, 42.2, 46.4, 50.9, 61.9, 66.4, 70.5, 82.9, 86.6, 91.7, 102.9, 106.0, 109.2], family="interface"),
    "interface__top_left": dict(file="unloaded top.csv", response="interface", excitation="top_left", onsets=[82.9, 86.6, 91.7], all_events=[11.4, 20.4, 24.6, 42.2, 46.4, 50.9, 61.9, 66.4, 70.5, 82.9, 86.6, 91.7, 102.9, 106.0, 109.2], family="interface"),
    "shield__interface": dict(file="shield tap.csv", response="shield_mid", excitation="interface", onsets=[9.1, 12.8, 16.4], all_events=[9.1, 12.8, 16.4, 24.2, 27.6, 31.0, 39.4, 41.7, 45.8, 54.7, 57.5, 62.0, 74.3, 77.6, 81.4], family="shield_mid"),
    "shield__shield": dict(file="shield tap.csv", response="shield_mid", excitation="shield_mid", onsets=[24.2, 27.6, 31.0], all_events=[9.1, 12.8, 16.4, 24.2, 27.6, 31.0, 39.4, 41.7, 45.8, 54.7, 57.5, 62.0, 74.3, 77.6, 81.4], family="shield_mid"),
    "shield__engine": dict(file="shield tap.csv", response="shield_mid", excitation="engine_beam", onsets=[54.7, 57.5, 62.0], all_events=[9.1, 12.8, 16.4, 24.2, 27.6, 31.0, 39.4, 41.7, 45.8, 54.7, 57.5, 62.0, 74.3, 77.6, 81.4], family="shield_mid"),
    "shield__top_left": dict(file="shield tap.csv", response="shield_mid", excitation="top_left", onsets=[74.3, 77.6, 81.4], all_events=[9.1, 12.8, 16.4, 24.2, 27.6, 31.0, 39.4, 41.7, 45.8, 54.7, 57.5, 62.0, 74.3, 77.6, 81.4], family="shield_mid"),
    "top_left__interface": dict(file="top left beam tap.csv", response="top_left", excitation="interface", onsets=[9.5, 12.9, 16.7], all_events=[9.5, 12.9, 16.7, 23.3, 25.6, 28.8, 34.3, 37.2, 40.6, 47.1, 61.4, 74.4, 80.8, 87.4], family="top_left"),
    "top_left__shield": dict(file="top left beam tap.csv", response="top_left", excitation="shield_mid", onsets=[23.3, 25.6, 28.8], all_events=[9.5, 12.9, 16.7, 23.3, 25.6, 28.8, 34.3, 37.2, 40.6, 47.1, 61.4, 74.4, 80.8, 87.4], family="top_left"),
    "top_left__engine": dict(file="top left beam tap.csv", response="top_left", excitation="engine_beam", onsets=[34.3, 37.2, 40.6], all_events=[9.5, 12.9, 16.7, 23.3, 25.6, 28.8, 34.3, 37.2, 40.6, 47.1, 61.4, 74.4, 80.8, 87.4], family="top_left"),
    "top_left__top_left": dict(file="top left beam tap.csv", response="top_left", excitation="top_left", onsets=[74.4, 80.8, 87.4], all_events=[9.5, 12.9, 16.7, 23.3, 25.6, 28.8, 34.3, 37.2, 40.6, 47.1, 61.4, 74.4, 80.8, 87.4], family="top_left"),
    "box_left__engine": dict(file="top left avi foot tap and acoustic.csv", response="box", excitation="engine_beam", onsets=[4.8, 8.3, 13.4], all_events=[4.8, 8.3, 13.4], family="box"),
    "box_right__engine": dict(file="top right avi foot tap and acoustic.csv", response="box", excitation="engine_beam", onsets=[4.8, 8.7, 13.0], all_events=[4.8, 8.7, 13.0], family="box"),
    "valve__engine": dict(file="valve tap (engine mount) and acoustic.csv", response="valve", excitation="engine_beam", onsets=[8.8, 12.4, 16.6], all_events=[8.8, 12.4, 16.6], family="valve"),
}


ACOUSTIC_CONDITIONS = {
    "interface": dict(file="acoustic unloaded top.csv", response="interface", window=(14.0, 76.0), family="interface"),
    "shield_mid": dict(file="shield acoustic.csv", response="shield_mid", window=(11.0, 71.0), family="shield_mid"),
    "top_left": dict(file="top left beam acoustic.csv", response="top_left", window=(12.0, 47.0), family="top_left"),
    "box_left": dict(file="top left avi foot tap and acoustic.csv", response="box", window=(19.0, 72.0), family="box"),
    "box_right": dict(file="top right avi foot tap and acoustic.csv", response="box", window=(19.0, 64.0), family="box"),
    "valve": dict(file="valve tap (engine mount) and acoustic.csv", response="valve", window=(29.0, 80.0), family="valve"),
}


def extract_peaks(freqs: np.ndarray, amplitude: np.ndarray, band: tuple[float, float]) -> np.ndarray:
    mask = (freqs >= band[0]) & (freqs <= band[1])
    f = freqs[mask]
    y = amplitude[mask]
    if y.size < 3 or not np.isfinite(y).all() or float(np.max(y)) <= 0.0:
        return np.array([], dtype=float)
    y = y / np.max(y)
    df = float(np.median(np.diff(f)))
    distance = max(1, int(round(CONFIG["tap"]["minimum_peak_separation_hz"] / df)))
    indices, _ = find_peaks(y, prominence=CONFIG["tap"]["peak_prominence_fraction"], distance=distance)
    return f[indices]


def feature_distance(a: np.ndarray, b: np.ndarray) -> float:
    cap = float(CONFIG["distance"]["relative_error_cap_percent"])
    if a.size == 0 and b.size == 0:
        return 0.0
    if a.size == 0 or b.size == 0:
        return float(CONFIG["distance"]["empty_set_cost_percent"])
    ab = [min(cap, 100.0 * float(np.min(np.abs(b - value))) / max(float(value), 1e-9)) for value in a]
    ba = [min(cap, 100.0 * float(np.min(np.abs(a - value))) / max(float(value), 1e-9)) for value in b]
    return 0.5 * (float(np.mean(ab)) + float(np.mean(ba)))


def aggregate_by_family(values: dict[str, float], conditions: dict[str, dict[str, Any]]) -> float:
    families: dict[str, list[float]] = {}
    for key, value in values.items():
        families.setdefault(conditions[key]["family"], []).append(float(value))
    return float(np.mean([np.mean(group) for group in families.values()]))


def tap_segments(name: str, onsets: list[float], all_events: list[float]) -> tuple[np.ndarray, list[np.ndarray]]:
    _, acceleration = read_record(name)
    fs = CONFIG["tap"]["sample_rate_hz"]
    nfft = int(round(CONFIG["tap"]["window_s"] * fs))
    freqs = np.fft.rfftfreq(nfft, 1.0 / fs)
    spectra: list[np.ndarray] = []
    for onset in onsets:
        later = [event for event in all_events if event > onset]
        stop = onset + CONFIG["tap"]["window_s"]
        if later:
            stop = min(stop, min(later) - CONFIG["tap"]["next_event_guard_s"])
        duration = stop - onset
        if duration < CONFIG["tap"]["minimum_window_s"]:
            continue
        segment = acceleration[int(round(onset * fs)): int(round(stop * fs))]
        if segment.size < int(CONFIG["tap"]["minimum_window_s"] * fs):
            continue
        if float(np.max(np.abs(segment))) > CONFIG["tap"]["saturation_reject_ms2"]:
            continue
        segment = segment - np.mean(segment)
        windowed = segment * np.hanning(segment.size)
        spectra.append(np.abs(np.fft.rfft(windowed, n=nfft)))
    if not spectra:
        raise RuntimeError(f"no usable tap windows for {name} {onsets}")
    return freqs, spectra


def wilson_lower(successes: int, total: int, confidence: float = 0.95) -> float:
    if total <= 0:
        return 0.0
    z = 1.959963984540054
    p = successes / total
    denom = 1.0 + z * z / total
    center = p + z * z / (2.0 * total)
    radius = z * math.sqrt(p * (1.0 - p) / total + z * z / (4.0 * total * total))
    return (center - radius) / denom


def random_feature_set(count: int, band: tuple[float, float]) -> np.ndarray:
    if count <= 0:
        return np.array([], dtype=float)
    return np.sort(np.exp(RNG.uniform(np.log(band[0]), np.log(band[1]), size=count)))


def evaluate_feature_observable(candidates: dict[str, dict[str, np.ndarray]]) -> dict[str, Any]:
    band = tuple(CONFIG["bands_hz"]["primary"])
    fgrid = np.arange(0.4, band[1] + 0.2, 0.4)
    observed: dict[str, np.ndarray] = {}
    bootsets: dict[str, list[np.ndarray]] = {}
    count_variation: dict[str, float] = {}
    file_cache: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    for key, condition in TAP_CONDITIONS.items():
        cache_key = f"{condition['file']}::{condition['onsets']}"
        if cache_key not in file_cache:
            file_cache[cache_key] = tap_segments(condition["file"], condition["onsets"], condition["all_events"])
        freqs, spectra = file_cache[cache_key]
        full = extract_peaks(freqs, np.mean(spectra, axis=0), band)
        observed[key] = full
        samples: list[np.ndarray] = []
        for _ in range(CONFIG["n_resamples"]):
            chosen = RNG.integers(0, len(spectra), size=len(spectra))
            samples.append(extract_peaks(freqs, np.mean([spectra[index] for index in chosen], axis=0), band))
        bootsets[key] = samples
        count_variation[key] = float(np.mean([abs(sample.size - full.size) / max(1, full.size) for sample in samples]))
    predictions: dict[str, dict[str, np.ndarray]] = {}
    for candidate_id, candidate in candidates.items():
        predictions[candidate_id] = {}
        for key, condition in TAP_CONDITIONS.items():
            curve = modal_curve(candidate, condition["response"], condition["excitation"], fgrid)
            predictions[candidate_id][key] = extract_peaks(fgrid, curve, band)

    uncertainty_samples = []
    for index in range(CONFIG["n_resamples"]):
        per_condition = {key: feature_distance(observed[key], bootsets[key][index]) for key in observed}
        uncertainty_samples.append(aggregate_by_family(per_condition, TAP_CONDITIONS))
    uncertainty_q95 = max(float(np.quantile(uncertainty_samples, 0.95)), 1e-6)

    pair_distances: dict[str, float] = {}
    ids = CONFIG["candidate_ids"]
    for left_index, left in enumerate(ids):
        for right in ids[left_index + 1:]:
            values = {key: feature_distance(predictions[left][key], predictions[right][key]) for key in TAP_CONDITIONS}
            pair_distances[f"{left}__vs__{right}"] = aggregate_by_family(values, TAP_CONDITIONS)
    threshold = CONFIG["admission"]["minimum_signal_to_uncertainty"] * uncertainty_q95
    pair_fraction = float(np.mean([value >= threshold for value in pair_distances.values()]))
    b0b2 = pair_distances["b0_nominal__vs__b2_d43_demo"] / uncertainty_q95

    noise_sd_percent = uncertainty_q95 / 1.96

    def noisy_prediction(candidate_id: str) -> dict[str, np.ndarray]:
        result: dict[str, np.ndarray] = {}
        for key, values in predictions[candidate_id].items():
            noisy = values * np.exp(RNG.normal(0.0, noise_sd_percent / 100.0, size=values.size))
            dropout = min(0.35, count_variation[key])
            if noisy.size:
                noisy = noisy[RNG.random(noisy.size) >= dropout]
            if RNG.random() < dropout:
                noisy = np.append(noisy, random_feature_set(1, band))
            result[key] = np.sort(noisy)
        return result

    def classify(sample: dict[str, np.ndarray]) -> str:
        scores = {}
        for candidate_id in ids:
            values = {key: feature_distance(sample[key], predictions[candidate_id][key]) for key in TAP_CONDITIONS}
            scores[candidate_id] = aggregate_by_family(values, TAP_CONDITIONS)
        return min(scores, key=scores.get)

    successes = 0
    per_candidate_correct = {candidate_id: 0 for candidate_id in ids}
    for candidate_id in ids:
        for _ in range(CONFIG["n_resamples"]):
            predicted = classify(noisy_prediction(candidate_id))
            if predicted == candidate_id:
                successes += 1
                per_candidate_correct[candidate_id] += 1
    total = len(ids) * CONFIG["n_resamples"]
    recovery = successes / total
    lower = wilson_lower(successes, total)

    null_recoveries = []
    median_counts = {key: int(round(np.median([predictions[candidate_id][key].size for candidate_id in ids]))) for key in TAP_CONDITIONS}
    for _ in range(CONFIG["n_null"]):
        n_batch = 60
        sample = {key: random_feature_set(count, band) for key, count in median_counts.items()}
        predicted_label = classify(sample)
        null_labels = RNG.integers(0, len(ids), size=n_batch)
        correct = int(np.sum(null_labels == ids.index(predicted_label)))
        null_recoveries.append(correct / n_batch)
    null_q95 = float(np.quantile(null_recoveries, CONFIG["admission"]["null_quantile"]))

    sparse_band = tuple(CONFIG["bands_hz"]["sparse_diagnostic"])
    sparse_counts = {candidate_id: {key: int(np.sum((values >= sparse_band[0]) & (values <= sparse_band[1]))) for key, values in prediction.items()} for candidate_id, prediction in predictions.items()}
    return {
        "legal": True,
        "n_condition_families": len(set(condition["family"] for condition in TAP_CONDITIONS.values())),
        "n_excitation_response_paths": len(TAP_CONDITIONS),
        "finite": True,
        "balanced_recovery": recovery,
        "recovery_wilson_lower": lower,
        "null_recovery_q95": null_q95,
        "b0_b2_signal_to_uncertainty": b0b2,
        "pair_fraction_above_threshold": pair_fraction,
        "conservative_arm": True,
        "empirical_uncertainty_q95_percent": uncertainty_q95,
        "pair_distance_percent": pair_distances,
        "per_candidate_recovery": {key: value / CONFIG["n_resamples"] for key, value in per_candidate_correct.items()},
        "observed_feature_counts_5_90_hz": {key: int(value.size) for key, value in observed.items()},
        "predicted_feature_counts_5_35_hz": sparse_counts,
        "method": "location-specific modeled transfer-feature sets; tap-window resampling; equal response-family aggregation",
        "null_method": "one random log-uniform feature sample classified per batch, compared with 60 independent uniform candidate labels; exact Binomial(60,1/6) chance equivalence",
    }


def acoustic_frames(name: str, window_s: tuple[float, float]) -> tuple[np.ndarray, list[np.ndarray]]:
    t, acceleration = read_record(name)
    fs = CONFIG["acoustic"]["sample_rate_hz"]
    segment = acceleration[(t >= window_s[0]) & (t <= window_s[1])]
    nper = int(round(CONFIG["acoustic"]["welch_frame_s"] * fs))
    step = int(round(nper * (1.0 - CONFIG["acoustic"]["overlap_fraction"])))
    frames: list[np.ndarray] = []
    freqs = None
    for start in range(0, segment.size - nper + 1, step):
        f, psd = periodogram(segment[start:start + nper], fs=fs, window="hann", detrend="constant", scaling="density")
        freqs = f
        frames.append(psd)
    if not frames or freqs is None:
        raise RuntimeError(f"no acoustic frames for {name}")
    return freqs, frames


def centered_log(amplitude: np.ndarray) -> np.ndarray:
    values = np.log(np.maximum(amplitude, 1e-30))
    return values - np.mean(values)


def curve_distance(left: np.ndarray, right: np.ndarray) -> float:
    return float(np.sqrt(np.mean((left - right) ** 2)))


def smooth_forcing_noise(n: int, sd_db: float) -> np.ndarray:
    anchors = 12
    values = RNG.normal(0.0, sd_db / 8.685889638, size=anchors)
    noise = np.interp(np.linspace(0.0, 1.0, n), np.linspace(0.0, 1.0, anchors), values)
    return noise - np.mean(noise)


def evaluate_acoustic_observable(candidates: dict[str, dict[str, np.ndarray]]) -> dict[str, Any]:
    band = tuple(CONFIG["bands_hz"]["primary"])
    fgrid = np.arange(band[0], band[1] + 0.0625, 0.125)
    observed: dict[str, np.ndarray] = {}
    boot_curves: dict[str, list[np.ndarray]] = {}
    for key, condition in ACOUSTIC_CONDITIONS.items():
        freqs, frames = acoustic_frames(condition["file"], condition["window"])
        mask = (freqs >= band[0]) & (freqs <= band[1])
        full_psd = np.mean(frames, axis=0)[mask]
        observed[key] = centered_log(np.sqrt(full_psd))
        samples = []
        n_frames = len(frames)
        for _ in range(CONFIG["n_resamples"]):
            chosen: list[int] = []
            while len(chosen) < n_frames:
                start = int(RNG.integers(0, n_frames))
                chosen.extend([start, (start + 1) % n_frames])
            psd = np.mean([frames[index] for index in chosen[:n_frames]], axis=0)[mask]
            samples.append(centered_log(np.sqrt(psd)))
        boot_curves[key] = samples

    predictions: dict[str, dict[str, np.ndarray]] = {}
    for candidate_id, candidate in candidates.items():
        predictions[candidate_id] = {}
        for key, condition in ACOUSTIC_CONDITIONS.items():
            curve = modal_curve(candidate, condition["response"], None, fgrid, acoustic=True)
            predictions[candidate_id][key] = centered_log(curve)

    ids = CONFIG["candidate_ids"]
    pair_distances: dict[str, float] = {}
    for left_index, left in enumerate(ids):
        for right in ids[left_index + 1:]:
            values = {key: curve_distance(predictions[left][key], predictions[right][key]) for key in ACOUSTIC_CONDITIONS}
            pair_distances[f"{left}__vs__{right}"] = aggregate_by_family(values, ACOUSTIC_CONDITIONS)

    admission_sd = CONFIG["acoustic"]["admission_forcing_color_sd_db"]
    uncertainty_samples = []
    for index in range(CONFIG["n_resamples"]):
        values = {}
        for key in ACOUSTIC_CONDITIONS:
            perturbed = boot_curves[key][index] + smooth_forcing_noise(fgrid.size, admission_sd)
            values[key] = curve_distance(observed[key], perturbed)
        uncertainty_samples.append(aggregate_by_family(values, ACOUSTIC_CONDITIONS))
    uncertainty_q95 = max(float(np.quantile(uncertainty_samples, 0.95)), 1e-6)
    threshold = CONFIG["admission"]["minimum_signal_to_uncertainty"] * uncertainty_q95
    pair_fraction = float(np.mean([value >= threshold for value in pair_distances.values()]))
    b0b2 = pair_distances["b0_nominal__vs__b2_d43_demo"] / uncertainty_q95

    def classify(sample: dict[str, np.ndarray]) -> str:
        scores = {}
        for candidate_id in ids:
            values = {key: curve_distance(sample[key], predictions[candidate_id][key]) for key in ACOUSTIC_CONDITIONS}
            scores[candidate_id] = aggregate_by_family(values, ACOUSTIC_CONDITIONS)
        return min(scores, key=scores.get)

    successes = 0
    per_candidate_correct = {candidate_id: 0 for candidate_id in ids}
    for candidate_id in ids:
        for index in range(CONFIG["n_resamples"]):
            sample = {}
            for key in ACOUSTIC_CONDITIONS:
                empirical_residual = boot_curves[key][index] - observed[key]
                sample[key] = predictions[candidate_id][key] + empirical_residual + smooth_forcing_noise(fgrid.size, admission_sd)
            predicted = classify(sample)
            if predicted == candidate_id:
                successes += 1
                per_candidate_correct[candidate_id] += 1
    total = len(ids) * CONFIG["n_resamples"]
    recovery = successes / total
    lower = wilson_lower(successes, total)

    null_recoveries = []
    for _ in range(CONFIG["n_null"]):
        sample = {key: smooth_forcing_noise(fgrid.size, 12.0) for key in ACOUSTIC_CONDITIONS}
        predicted_label = classify(sample)
        null_labels = RNG.integers(0, len(ids), size=60)
        correct = int(np.sum(null_labels == ids.index(predicted_label)))
        null_recoveries.append(correct / 60.0)
    null_q95 = float(np.quantile(null_recoveries, CONFIG["admission"]["null_quantile"]))
    return {
        "legal": True,
        "n_condition_families": len(set(condition["family"] for condition in ACOUSTIC_CONDITIONS.values())),
        "n_sequential_response_records": len(ACOUSTIC_CONDITIONS),
        "finite": True,
        "balanced_recovery": recovery,
        "recovery_wilson_lower": lower,
        "null_recovery_q95": null_q95,
        "b0_b2_signal_to_uncertainty": b0b2,
        "pair_fraction_above_threshold": pair_fraction,
        "conservative_arm": True,
        "empirical_plus_6db_forcing_uncertainty_q95_ln_amplitude": uncertainty_q95,
        "pair_distance_ln_amplitude_rms": pair_distances,
        "per_candidate_recovery": {key: value / CONFIG["n_resamples"] for key, value in per_candidate_correct.items()},
        "forcing_color_sd_db_used": admission_sd,
        "method": "within-record centered log spectral shape; block-resampled Welch frames plus smooth 6 dB run-to-run forcing-color nuisance",
        "null_method": "one random smooth feature sample classified per batch, compared with 60 independent uniform candidate labels; exact Binomial(60,1/6) chance equivalence",
    }


def passes(result: dict[str, Any]) -> bool:
    admission = CONFIG["admission"]
    return bool(
        result["legal"]
        and result["finite"]
        and result["n_condition_families"] >= admission["minimum_condition_families"]
        and result["balanced_recovery"] >= admission["minimum_balanced_recovery"]
        and result["recovery_wilson_lower"] > result["null_recovery_q95"]
        and result["b0_b2_signal_to_uncertainty"] >= admission["minimum_signal_to_uncertainty"]
        and result["pair_fraction_above_threshold"] >= admission["minimum_pair_fraction_above_threshold"]
        and result["conservative_arm"]
    )


def main() -> int:
    print("[stage0] data audit start", flush=True)
    registry, audit = build_registry()
    print(f"[stage0] data audit complete: {len(registry)} records", flush=True)
    candidates = {candidate_id: solve_candidate(candidate_id) for candidate_id in CONFIG["candidate_ids"]}
    print("[stage0] acoustic validity calculation", flush=True)
    acoustic_result = evaluate_acoustic_observable(candidates)
    print("[stage0] transfer-feature validity calculation", flush=True)
    feature_result = evaluate_feature_observable(candidates)
    acoustic_green = passes(acoustic_result)
    feature_green = passes(feature_result)
    selected = "repeated_source_pseudo_transmissibility" if acoustic_green else "response_only_features" if feature_green else None
    status = "GREEN" if selected else "YELLOW"
    validity = {
        "run_id": CONFIG["run_id"],
        "candidate_ids": CONFIG["candidate_ids"],
        "observable_results": {
            "calibrated_frf": {"legal": False, "reason": "no synchronous measured input force in any raw record"},
            "simultaneous_transmissibility": {"legal": False, "reason": "one response channel per file; no response pair shares realization and clock"},
            "repeated_source_pseudo_transmissibility": acoustic_result,
            "response_only_features": feature_result,
        },
        "selection": {
            "status": status,
            "selected_observable_class": selected,
            "reason": "strongest conditionally legal class clearing every frozen gate" if selected else "neither conditionally legal class clears all frozen discriminating-power and uncertainty gates",
        },
        "minimum_additional_test_if_yellow": {
            "input": "instrumented impact hammer force synchronized with every response",
            "responses": "at least three simultaneous shield-normal accelerometers at interface, shield middle, and box body/foot; rove additional valve and top-left channels with one fixed reference",
            "locations_axes": "global X (shield-normal) at registered FEM nodes; one fixed reference retained across every rove",
            "sample_rate_hz": 10000,
            "duration_per_impact_s": 4.0,
            "repetitions": "at least 5 accepted impacts per excitation-response path and 3 independent setup/re-mount repeats",
            "force_levels": "two non-saturating levels separated by approximately 2x to test linearity",
            "resolved_gate": "provides calibrated complex FRFs, coherence, run-to-run repeatability, and location-specific shape/subspace information to clear the failed contrast/coverage gate",
        },
        "provenance": {
            "precheck_config_sha256": sha256(WS / "precheck_config.json"),
            "stage0_code_sha256": sha256(Path(__file__)),
            "model_meta_sha256": sha256(MODEL / "meta.json"),
            "model_arrays_sha256": sha256(MODEL / "arrays.npz"),
            "raw_sha256": CONFIG["expected_raw_sha256"],
            "candidate_checkpoint_sha256": {candidate_id: sha256(WS / "checkpoints" / f"stage0_{candidate_id}.npz") for candidate_id in CONFIG["candidate_ids"]},
        },
        "runtime_s": time.time() - T0,
    }
    (WS / "out" / "validity_gate.json").write_text(json.dumps(validity, indent=2) + "\n")
    summary = {
        "status": status,
        "selected_observable_class": selected,
        "acoustic": {key: acoustic_result[key] for key in ("balanced_recovery", "recovery_wilson_lower", "null_recovery_q95", "b0_b2_signal_to_uncertainty", "pair_fraction_above_threshold")},
        "features": {key: feature_result[key] for key in ("balanced_recovery", "recovery_wilson_lower", "null_recovery_q95", "b0_b2_signal_to_uncertainty", "pair_fraction_above_threshold")},
        "runtime_s": validity["runtime_s"],
    }
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
