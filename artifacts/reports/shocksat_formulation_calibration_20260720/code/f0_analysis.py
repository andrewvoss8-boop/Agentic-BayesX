#!/usr/bin/env python3
"""f0_analysis — F0 discriminating checks (c) and result-append for (a)/(b). NO new eigensolves:
(c) rescinds nothing and rescores the two EXISTING enriched packages per channel/region.
Per-channel P1' values here are DIAGNOSTICS (the headline stays SW._grade_bands medians)."""
from __future__ import annotations
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C                                   # noqa: E402

SW = C.SW
MET = SW.MET
WFW = C.WFW


def region_of_daq(m, daq_pts, gids_by_region):
    pass  # region mapping is done via nearest node PID below


def perchannel(pkg, fold):
    """Per-channel P1' on the held-out drive of one fold (train-side warp; exact convention)."""
    caches = SW.load_caches()
    one = np.ones(len(pkg.free_names))
    tks = [k for k in C.DEV_KEYS if k != fold]
    rho, bm = SW._train_warp(pkg, one, tks, caches, True, None, None)
    c = caches[fold]
    fc = c["freqs"]
    fmask = None
    if bm:
        fm = np.zeros(len(fc), bool)
        for tk, mmask in bm.items():
            if mmask.shape[0] == fm.shape[0]:
                fm |= mmask
        fmask = fm if fm.sum() >= SW.MIN_BAND else None
    logHp = np.log10(np.abs(WFW.predict_H(pkg, one, fold, fc, windowed=True)) + 1e-300)
    ypw = MET.apply_scale_warp(logHp, fc, rho)
    bmask = (fc >= 45.0) & (fc < min(200.0, c["top"])) & c["band"]
    sel = bmask & fmask if fmask is not None else bmask
    if sel.sum() < 8:
        sel = bmask
    rows, cols = SW._usable(pkg, c, bmask)
    out = {}
    for r, ci in zip(rows, cols):
        ym = np.log10(np.abs(c["H1"][ci][sel]) + 1e-300)
        p1 = MET.frac_corr(ypw[r][sel], ym)
        if not np.isnan(p1):
            out[str(c["daq"][ci])] = float(p1)
    return out


def daq_regions():
    """daq -> region file-name via nearest node's shell PID (diagnosis convention)."""
    F = C.F
    m = F.load_model()
    import json as J
    ps = m["pshell"]
    xyz = np.asarray(m["xyz"], float)
    q = np.asarray(m["cquad4"])
    gids = np.asarray(m["gids"])
    g2i = {int(g): i for i, g in enumerate(gids)}
    node_pid = {}
    for row in q:
        for g in row[2:6]:
            node_pid.setdefault(int(g), int(row[1]))
    chmap = F.channels_map()
    if isinstance(ps, str):
        ps = J.loads(ps)
    out = {}
    for dq, (pt, ax) in chmap.items():
        d = np.linalg.norm(xyz - np.asarray(pt, float), axis=1)
        order = np.argsort(d)
        for i in order[:60]:
            g = int(gids[i])
            if g in node_pid:
                out[str(dq)] = (ps[str(node_pid[g])].get("file", "?"), ax)
                break
    return out


def pair_cluster(pkg, flo=140.0, fhi=190.0):
    prs = np.asarray(pkg.pairs)
    fe = np.asarray(pkg.freqs_el, float)
    mf = np.asarray(pkg.mfreqs, float)
    rows = []
    for a, b, macv in prs:
        fm = mf[int(b)] if int(b) < len(mf) else np.nan
        if flo <= fm <= fhi:
            rows.append({"f_model": float(fe[int(a)]), "f_meas": float(fm), "mac": float(macv)})
    return sorted(rows, key=lambda r: r["f_meas"])


def main():
    A = C.WP.load("A0_wide__enr")
    B = C.WP.load("mr2_elem5__xenr")
    regmap = daq_regions()
    by_region = {}
    fold_summ = {}
    for fold in C.DEV_KEYS:
        pa = perchannel(A, fold)
        pb = perchannel(B, fold)
        common = sorted(set(pa) & set(pb))
        deltas = {d: pb[d] - pa[d] for d in common}
        fold_summ[fold] = {"n_common": len(common),
                           "median_delta": float(np.median(list(deltas.values())))}
        for d, dv in deltas.items():
            reg, ax = regmap.get(d, ("?", "?"))
            by_region.setdefault(f"{reg}|{ax}", []).append(dv)
    reg_table = {k: {"n": len(v), "mean_delta": float(np.mean(v)),
                     "median_delta": float(np.median(v))}
                 for k, v in sorted(by_region.items(), key=lambda kv: -np.mean(kv[1]))}
    clA = pair_cluster(A)
    clB = pair_cluster(B)
    out = {"per_fold": fold_summ, "per_region_axis_delta_P1p": reg_table,
           "pair_cluster_140_190": {"A1": clA, "mr2_elem5": clB},
           "note": "delta = mr2_elem5 - A1 per-channel held-out sub-200 P1' (diagnostic only)",
           "ts": C.now()}
    json.dump(out, open(os.path.join(C.MY_OUT, "f0", "check_c_residual_signature.json"), "w"),
              indent=1)
    top = list(reg_table.items())[:8]
    for k, v in top:
        print(f"{k:28s} n{v['n']:3d}  mean {v['mean_delta']:+.3f}  med {v['median_delta']:+.3f}")
    print("cluster A1:", [(round(r['f_model'], 1), round(r['f_meas'], 1), round(r['mac'], 2)) for r in clA])
    print("cluster mr2:", [(round(r['f_model'], 1), round(r['f_meas'], 1), round(r['mac'], 2)) for r in clB])
    C.flush_vault_guard("f0_analysis")


if __name__ == "__main__":
    main()
