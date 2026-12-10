#!/usr/bin/env python3
"""Shared FEM + observable library for the MPL existing-data-only conditional campaign.

Adapted from the frozen predecessor `stage0.py` (hash recorded in REUSED_code.sha256) and corrected to the
present quantity contract: observed peaks are compared with SAME-PATH modeled transfer features, never with an
undriven eigenfrequency list; sequential output ratios are never called transmissibility.

Provides:
  - candidate scalar assembly from frozen candidate specs + the 6-parameter common log-multiplier update,
  - budget-ledgered full-order eigensolves (static condensation over massless DOFs, float64, BLAS pinned by env),
  - full mode-shape recovery on master DOFs (for strain energy / basis projection),
  - per-class reduced modal projection (basis = class-own nominal modes <= 300 Hz; M_red = I),
  - modal transfer accelerance curves, peak extraction, symmetric capped feature distance, family aggregation.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import scipy.linalg as sla
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from scipy.signal import find_peaks

WS = Path(__file__).resolve().parents[1]
REPO = WS.parents[2]
MODEL = REPO / "artifacts" / "reports" / "mpl_stand_fem_rebuild_20260611" / "out" / "model"
PRED = REPO / "artifacts" / "reports" / "mpl_agentic_remodel_bayes_20260720"
CFG = json.loads((PRED / "precheck_config.json").read_text())

META = json.loads((MODEL / "meta.json").read_text())
ARR = np.load(MODEL / "arrays.npz", allow_pickle=False)
GRID_IDS = ARR["grid_ids"]
MASTER_DOFS = ARR["master_dofs"]
SPC = ARR["spc_master_idx"]
REGION = ARR["region"].astype(str)
NM = int(META["ndof_master"])
GP = {int(g): i for i, g in enumerate(GRID_IDS)}
KG = {n: sp.load_npz(MODEL / "groups" / f"K_{n}.npz") for n in META["K_groups"]}
MG = {n: sp.load_npz(MODEL / "groups" / f"M_{n}.npz") for n in META["M_groups"]}
NOMINAL = dict(META["nominal_scalars"])

COMMON = ["K_shield_bend", "K_shield_mem", "K_beam_wall", "K_beam_rest", "K_plate_bend", "K_bush_joints"]
BAND = tuple(CFG["bands_hz"]["primary"])
BASIS_FMAX_HZ = 300.0
LOC_GRID = {"interface": 800071, "shield_mid": 800038, "top_left": 1510, "valve": 910009,
            "box": 900002, "engine_beam": 952}

EIG_LOG = WS / "out" / "eigensolve_log.jsonl"
EIG_BUDGET = 120


def _master_row(grid: int) -> int:
    found = np.where(MASTER_DOFS == 6 * GP[grid])[0]
    if found.size != 1:
        raise RuntimeError(f"global X DOF missing/ambiguous for grid {grid}")
    return int(found[0])


LOC_ROW = {n: _master_row(g) for n, g in LOC_GRID.items()}
SHIELD_ROWS = np.array([_master_row(int(g)) for g, r in zip(GRID_IDS, REGION) if r == "shield"], dtype=int)
LOC_INDEX = {n: i for i, n in enumerate(LOC_GRID)}


def candidate_scalars(spec: dict, theta: np.ndarray | None = None) -> dict[str, float]:
    """Effective scalars = nominal * class_defining * exp(theta) on the 6 common groups."""
    s = dict(NOMINAL)
    for k, v in spec["class_defining_fixed_scalars"].items():
        s[k] = float(v)
    if theta is not None:
        if not spec["updatable_by_common_property_vector"]:
            raise RuntimeError(f"{spec['candidate_id']} is not updatable")
        for g, t in zip(COMMON, np.asarray(theta, dtype=float)):
            s[g] = s.get(g, 1.0) * float(np.exp(t))
    return s


def load_spec(cid: str) -> dict:
    return json.loads((WS / "candidates" / f"{cid}.json").read_text())


def build_matrices(scalars: dict[str, float]) -> tuple[sp.csr_matrix, sp.csr_matrix]:
    K = None
    M = None
    for n, mat in KG.items():
        c = float(scalars.get(f"K_{n}", 1.0))
        if c != 0.0:
            K = c * mat if K is None else K + c * mat
    for n, mat in MG.items():
        c = float(scalars.get(f"M_{n}", 1.0))
        if c != 0.0:
            M = c * mat if M is None else M + c * mat
    return K.tocsr(), M.tocsr()


def _eig_count() -> int:
    if not EIG_LOG.is_file():
        return 0
    return sum(1 for line in EIG_LOG.read_text().splitlines() if line.strip())


def full_solve(scalars: dict[str, float], fix_feet: bool, fmax_hz: float = BASIS_FMAX_HZ,
               tag: str = "") -> dict[str, np.ndarray]:
    """Budget-ledgered full-order eigensolve; returns freqs and full M-normalized shapes on master DOFs."""
    used = _eig_count()
    if used >= EIG_BUDGET:
        raise RuntimeError(f"eigensolve budget exhausted ({used}/{EIG_BUDGET})")
    t0 = time.time()
    K, M = build_matrices(scalars)
    fixed = SPC if fix_feet else np.array([], dtype=int)
    free = np.setdiff1d(np.arange(NM), fixed)
    dead = free[K.diagonal()[free] == 0.0]
    if dead.size:
        if np.max(np.abs(M.diagonal()[dead])) != 0.0:
            raise RuntimeError("zero-stiffness DOF carries mass")
        free = np.setdiff1d(free, dead)
    Kf = K[np.ix_(free, free)].tocsc()
    Mf = M[np.ix_(free, free)].tocsr()
    mdiag = Mf.diagonal()
    massive = np.where(mdiag > 0.0)[0]
    massless = np.where(mdiag == 0.0)[0]
    lu = spla.splu(Kf[np.ix_(massless, massless)].tocsc())
    S = lu.solve(Kf[np.ix_(massless, massive)].toarray())
    Kred = Kf[np.ix_(massive, massive)].toarray() - Kf[np.ix_(massive, massless)].toarray() @ S
    Mred = Mf[np.ix_(massive, massive)].toarray()
    Kred = 0.5 * (Kred + Kred.T)
    w2, V = sla.eigh(Kred, Mred, subset_by_value=(-np.inf, (2.0 * np.pi * fmax_hz) ** 2), driver="gvx")
    freqs = np.sign(w2) * np.sqrt(np.abs(w2)) / (2.0 * np.pi)
    phi = np.zeros((NM, V.shape[1]))
    phi[free[massive]] = V
    phi[free[massless]] = -S @ V
    dt = time.time() - t0
    EIG_LOG.parent.mkdir(parents=True, exist_ok=True)
    with EIG_LOG.open("a") as fh:
        fh.write(json.dumps({"n": used + 1, "tag": tag, "fmax_hz": fmax_hz, "n_modes": int(freqs.size),
                             "fix_feet": fix_feet, "runtime_s": round(dt, 2), "t": time.time()}) + "\n")
    return {"freqs": freqs, "phi": phi}


# ---------------- reduced projection ----------------

def build_reduced(spec: dict, sol: dict[str, np.ndarray]) -> dict:
    """Project the 6 common groups + fixed remainder onto the class-own nominal basis. M_red = I."""
    phi = sol["phi"]
    base = candidate_scalars(spec)  # theta = 0 effective scalars
    K_common = {}
    for g in COMMON:
        gname = g[2:]  # strip K_
        c = float(base.get(g, 1.0))
        K_common[g] = phi.T @ (c * KG[gname] @ phi)
    Kfix = None
    for n, mat in KG.items():
        key = f"K_{n}"
        if key in COMMON:
            continue
        c = float(base.get(key, 1.0))
        if c == 0.0:
            continue
        contrib = phi.T @ (c * mat @ phi)
        Kfix = contrib if Kfix is None else Kfix + contrib
    return {
        "freqs0": sol["freqs"].copy(),
        "K_common": {g: 0.5 * (m + m.T) for g, m in K_common.items()},
        "K_fixed": 0.5 * (Kfix + Kfix.T),
        "loc": phi[[LOC_ROW[n] for n in LOC_GRID]],          # (6, m)
        "acoustic": phi[SHIELD_ROWS].sum(axis=0),            # (m,)
    }


def reduced_solve(red: dict, theta: np.ndarray) -> dict[str, np.ndarray]:
    A = red["K_fixed"].copy()
    for g, t in zip(COMMON, np.asarray(theta, dtype=float)):
        A += np.exp(t) * red["K_common"][g]
    w2, Q = sla.eigh(0.5 * (A + A.T))
    freqs = np.sign(w2) * np.sqrt(np.abs(w2)) / (2.0 * np.pi)
    return {"freqs": freqs, "phi_loc": red["loc"] @ Q, "acoustic_force": red["acoustic"] @ Q}


def modal_data_from_full(sol: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    phi = sol["phi"]
    return {"freqs": sol["freqs"], "phi_loc": phi[[LOC_ROW[n] for n in LOC_GRID]],
            "acoustic_force": phi[SHIELD_ROWS].sum(axis=0)}


# ---------------- observable ----------------

def modal_curve(md: dict[str, np.ndarray], output: str, excitation: str | None,
                fgrid: np.ndarray, zeta: float = 0.03, acoustic: bool = False) -> np.ndarray:
    fr = md["freqs"]
    po = md["phi_loc"][LOC_INDEX[output]]
    mi = md["acoustic_force"] if acoustic else md["phi_loc"][LOC_INDEX[str(excitation)]]
    keep = fr >= 1.0
    wr = 2.0 * np.pi * np.maximum(fr[keep], 1e-9)
    w = 2.0 * np.pi * fgrid
    denom = wr[:, None] ** 2 - w[None, :] ** 2 + 2j * zeta * wr[:, None] * w[None, :]
    resp = np.sum((mi[keep] * po[keep])[:, None] / denom, axis=0)
    amp = np.abs(-w ** 2 * resp)
    if acoustic:
        amp = amp / np.sqrt(np.maximum(fgrid, 1.0))
    return amp


def extract_peaks(freqs: np.ndarray, amp: np.ndarray, band: tuple[float, float] = BAND,
                  prominence: float | None = None, separation_hz: float | None = None) -> np.ndarray:
    prominence = CFG["tap"]["peak_prominence_fraction"] if prominence is None else prominence
    separation_hz = CFG["tap"]["minimum_peak_separation_hz"] if separation_hz is None else separation_hz
    mask = (freqs >= band[0]) & (freqs <= band[1])
    f, y = freqs[mask], amp[mask]
    if y.size < 3 or not np.isfinite(y).all() or float(np.max(y)) <= 0.0:
        return np.array([], dtype=float)
    y = y / np.max(y)
    df = float(np.median(np.diff(f)))
    idx, _ = find_peaks(y, prominence=prominence, distance=max(1, int(round(separation_hz / df))))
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


def directional_distance(o: float, model_feats: np.ndarray) -> float:
    cap = float(CFG["distance"]["relative_error_cap_percent"])
    if model_feats.size == 0:
        return float(CFG["distance"]["empty_set_cost_percent"])
    return min(cap, 100.0 * float(np.min(np.abs(model_feats - o))) / max(o, 1e-9))


TAP_PATHS = {  # path -> (response, excitation, family)
    "interface__interface": ("interface", "interface", "interface"),
    "interface__engine": ("interface", "engine_beam", "interface"),
    "interface__shield": ("interface", "shield_mid", "interface"),
    "interface__top_left": ("interface", "top_left", "interface"),
    "shield__interface": ("shield_mid", "interface", "shield_mid"),
    "shield__shield": ("shield_mid", "shield_mid", "shield_mid"),
    "shield__engine": ("shield_mid", "engine_beam", "shield_mid"),
    "shield__top_left": ("shield_mid", "top_left", "shield_mid"),
    "top_left__interface": ("top_left", "interface", "top_left"),
    "top_left__shield": ("top_left", "shield_mid", "top_left"),
    "top_left__engine": ("top_left", "engine_beam", "top_left"),
    "top_left__top_left": ("top_left", "top_left", "top_left"),
    "box_left__engine": ("box", "engine_beam", "box"),
    "box_right__engine": ("box", "engine_beam", "box"),
    "valve__engine": ("valve", "engine_beam", "valve"),
}
FAMILIES = ["interface", "shield_mid", "top_left", "box", "valve"]
FGRID = np.arange(0.4, BAND[1] + 0.2, 0.4)


def model_features(md: dict[str, np.ndarray], zeta: float = 0.03, fgrid: np.ndarray | None = None,
                   prominence: float | None = None, separation_hz: float | None = None) -> dict[str, np.ndarray]:
    fg = FGRID if fgrid is None else fgrid
    out = {}
    for path, (resp, exc, _fam) in TAP_PATHS.items():
        curve = modal_curve(md, resp, exc, fg, zeta=zeta)
        out[path] = extract_peaks(fg, curve, prominence=prominence, separation_hz=separation_hz)
    return out


def family_loss(observed: dict[str, np.ndarray], predicted: dict[str, np.ndarray],
                families: list[str]) -> float:
    grp: dict[str, list[float]] = {}
    for path, (_r, _e, fam) in TAP_PATHS.items():
        if fam in families and path in observed:
            grp.setdefault(fam, []).append(feature_distance(observed[path], predicted[path]))
    return float(np.mean([np.mean(v) for v in grp.values()]))
