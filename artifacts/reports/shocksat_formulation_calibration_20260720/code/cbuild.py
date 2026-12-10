#!/usr/bin/env python3
"""cbuild — CONTINUOUS formulation operator + affine stiffness splits (D0-B/J, V-gates V1/V2).

The pilot's mfops formulation op is menu-only (ts_t in {0.35, 5/6, 5.0}). Calibration needs
continuous ts in [5/6, 5.0]. fe_core is affine in both knobs (Db = E t^3 br /(12(1-nu^2)),
Ds = G ts t), so per PID:  K(br, ts) = K_m + br*K_b + ts*K_s  EXACTLY (checked by V1 at held-out
points; V2 checks bitwise equality with the mfops path at the winner's menu values).
"""
from __future__ import annotations
import json
import os
import sys
import time

import numpy as np
import scipy.sparse as sp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C                                   # noqa: E402

sys.path.insert(0, os.path.join(C.PILOT, "code"))
import mfops as MO                                    # noqa: E402

F, ACT = C.F, C.ACT
TS0 = 5.0 / 6.0
BR_RANGE = (0.7, 1.4)
TS_RANGE = (TS0, 5.0)
SPLITD = os.path.join(C.WS, "data", "splits")
os.makedirs(SPLITD, exist_ok=True)


def _assemble_pid(m, pid, br, ts):
    m2 = dict(m)
    m2["pshell"] = dict(m["pshell"])
    p0 = dict(m2["pshell"][str(int(pid))])
    p0["bend_ratio"] = p0["bend_ratio"] * br
    p0["ts_t"] = float(ts)
    m2["pshell"][str(int(pid))] = p0
    K, _, _ = F.assemble_shell(m2, int(pid))
    return K


def region_splits(pid, m=None):
    """(K_at_default, K_b per unit br, K_s per unit ts) for one PID, cached on disk."""
    fp = os.path.join(SPLITD, f"split_{pid}.npz")
    if os.path.exists(fp):
        z = np.load(fp, allow_pickle=True)
        mk = lambda pre: sp.csr_matrix((z[pre + "_data"], z[pre + "_indices"], z[pre + "_indptr"]),
                                       shape=tuple(z["shape"]))
        return mk("K0"), mk("Kb"), mk("Ks")
    if m is None:
        m = F.load_model()
    K0 = _assemble_pid(m, pid, 1.0, TS0)
    K_b = (_assemble_pid(m, pid, 2.0, TS0) - K0).tocsr()
    K_s = (_assemble_pid(m, pid, 1.0, TS0 + 1.0) - K0).tocsr()
    d = {"shape": np.array(K0.shape)}
    for pre, K in (("K0", K0.tocsr()), ("Kb", K_b), ("Ks", K_s)):
        d[pre + "_data"], d[pre + "_indices"], d[pre + "_indptr"] = K.data, K.indices, K.indptr
    np.savez_compressed(fp, **d)
    return K0.tocsr(), K_b, K_s


def build_model_blocks_cont(spec):
    """mfops.build_model_blocks with the ts menu check REPLACED by a continuous range check.
    Non-formulation specs delegate to mfops unchanged."""
    kinds = {o["op"] for o in spec["ops"]}
    if kinds != {"formulation"}:
        return MO.build_model_blocks(spec)
    m = F.load_model()
    NDOF = 6 * len(m["gids"])
    pid_K = {p: MO._stored_shell_K(p, NDOF) for p in ACT.SHELL_PIDS}
    Mcur = ACT.expand_csr(sp.load_npz(os.path.join(F.MATD, "M.npz")), NDOF)
    extra, excluded = {}, set()
    info = {"quality": None, "moved_nodes": 0}
    for o in spec["ops"]:
        br = float(o.get("br_scale", 1.0))
        tst = o.get("ts_t", None)
        if not (BR_RANGE[0] - 1e-12 <= br <= BR_RANGE[1] + 1e-12):
            raise ValueError(f"cont formulation: br_scale {br} outside {BR_RANGE}")
        if tst is not None:
            tst = float(tst)
            if not (TS_RANGE[0] - 1e-9 <= tst <= TS_RANGE[1] + 1e-9):
                raise ValueError(f"cont formulation: ts_t {tst} outside {TS_RANGE}")
        if br == 1.0 and (tst is None or abs(tst - TS0) < 1e-12):
            continue                                   # exact no-op leg: leave pid in its group
        for pid in o["pids"]:
            Kn = _assemble_pid(m, int(pid), br, TS0 if tst is None else tst)
            name = o.get("name", f"form_{pid}")
            extra[name] = extra.get(name, sp.csr_matrix((NDOF, NDOF))) + Kn
            excluded.add(int(pid))
    if not excluded:
        raise ValueError("cont formulation: all ops are exact no-ops")
    info["n_form_pids"] = len(excluded)
    blocks = MO._group_blocks(m, pid_K, excluded, NDOF)
    blocks.update(extra)
    blocks["_fixed_bush99"] = MO._stored_pref_K("bush_99", NDOF)
    blocks["__M__"] = Mcur
    return m, blocks, info


def run_vgates():
    """V1 affine identity at held-out points; V2 equality with mfops at the winner's menu values."""
    out = {}
    m = F.load_model()
    # V1 on the smallest region (302) and one thick region (601)
    for pid in (302, 601):
        K0, Kb, Ks = region_splits(pid, m)
        errs = []
        for br, ts in ((1.2327736529833717, 2.5), (0.8, 4.0), (1.4, TS0), (1.0, 5.0)):
            Kd = _assemble_pid(m, pid, br, ts)
            Ka = K0 + (br - 1.0) * Kb + (ts - TS0) * Ks
            errs.append(float(abs(Kd - Ka).max() / abs(Kd).max()))
        out[f"V1_affine_pid{pid}"] = {"max_rel_err": max(errs), "bar": 1e-9,
                                      "pass": bool(max(errs) <= 1e-9)}
    # V2: continuous builder == mfops builder on the pilot winner spec (menu values)
    spec = json.load(open(os.path.join(C.PILOT, "out", "candidate_specs", "mr2_elem5.json")))
    _, b1, _ = MO.build_model_blocks(dict(spec))
    _, b2, _ = build_model_blocks_cont(dict(spec))
    keys_eq = sorted(b1) == sorted(b2)
    md = 0.0
    for k in b1:
        d = abs(b1[k] - b2[k]).max() if k != "__M__" else abs(b1[k] - b2[k]).max()
        md = max(md, float(d))
    out["V2_menu_identity"] = {"keys_equal": bool(keys_eq), "max_abs_diff": md, "bar": 0.0,
                              "pass": bool(keys_eq and md == 0.0)}
    out["ts"] = C.now()
    prev = {}
    vp = os.path.join(C.MY_OUT, "vgates.json")
    if os.path.exists(vp):
        prev = json.load(open(vp))
    prev.update(out)
    json.dump(prev, open(vp, "w"), indent=1)
    print(json.dumps(out, indent=1))
    C.flush_vault_guard("vgates_cbuild")
    return out


if __name__ == "__main__":
    run_vgates()
