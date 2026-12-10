#!/usr/bin/env python3
"""run_stages — stage driver for the FORMULATION CALIBRATION card. All stages resumable.

Stages (serial, one per invocation):
  baseline      A0 reference (CREF/BFRQ) via pilot pipeline (resume-skip)
  specs_a       write out/pending_specs for: f0ctrl_p203 (F0 discriminating check (a), pre-registered
                control region PID 203) and mr2_elem5_ident (identity re-score, D0-F)
  one           score the next pending spec through the pilot pipeline (exact-basis path)
  identity      compare mr2_elem5_ident exact vs the pilot's pinned number -> out/identity_mr2.json
  a1_refit      per-fold amplitude theta' refit of the A1 baseline (A0_wide__enr basis; no ops),
                fresh exact enrichment per fold, held-out score -> out/refit_partials/A1__<fold>.json
"""
from __future__ import annotations
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C                                   # noqa: E402

sys.path.insert(0, os.path.join(C.PILOT, "code"))
import pipeline as PL                                 # noqa: E402
import finalists as FIN                               # noqa: E402

MR2_PINNED = None  # loaded lazily from the pilot partials (read-only)
RPD = os.path.join(C.MY_OUT, "refit_partials")
os.makedirs(RPD, exist_ok=True)


def _pilot_mr2():
    p = os.path.join(C.PILOT, "out", "partials", "mr2_elem5.json")
    return json.load(open(p))


def cmd_specs_a():
    pend = os.path.join(C.MY_OUT, "pending_specs")
    os.makedirs(pend, exist_ok=True)
    # F0 discriminating check (a): SAME op values as the winner, on dissimilar thin welded wall 203
    f0 = {"cid": "f0ctrl_p203", "track": "f0_control", "round": 0,
          "ops": [{"op": "formulation", "pids": [203], "name": "ctrlform203",
                   "br_scale": 1.2327736529833717, "ts_t": 5.0}],
          "rationale": "F0 §2.3(a) control: same edit on physically-dissimilar thin welded top-box "
                       "wall (1832 quads vs winner 3200; no thick section/bolt land/corner radius)",
          "evidence": "pre-registered in out/f0/checks.json BEFORE scoring"}
    # Identity re-score of the pilot winner through THIS pipeline (D0-F)
    ident = json.load(open(os.path.join(C.PILOT, "out", "candidate_specs", "mr2_elem5.json")))
    ident = dict(ident)
    ident["cid"] = "mr2_elem5_ident"
    ident["rationale"] = "identity re-score of the pilot winner (bar |d| <= 0.01)"
    for s in (f0, ident):
        p = os.path.join(pend, f"{s['cid']}.json")
        if not os.path.exists(p):
            json.dump(s, open(p, "w"), indent=1)
            print("spec written:", s["cid"])
    C.flush_vault_guard("specs_a")


def cmd_identity():
    mine = json.load(open(os.path.join(C.PARTD, "mr2_elem5_ident.json")))
    pil = _pilot_mr2()
    d = abs(mine["exact_sub200"] - pil["exact_sub200"])
    out = {"mine": mine["exact_sub200"], "pilot_pinned": pil["exact_sub200"],
           "abs_diff": d, "bar": 0.01, "pass": bool(d <= 0.01),
           "folds_mine": mine["exact_folds"], "folds_pilot": pil["exact_folds"],
           "ts": C.now()}
    C.assert_finite({"d": d}, "identity")
    json.dump(out, open(os.path.join(C.MY_OUT, "identity_mr2.json"), "w"), indent=1)
    print(f"identity: |d| = {d:.2e} (bar 0.01) pass={out['pass']}")
    C.flush_vault_guard("identity")


def cmd_a1_refit():
    """Per-fold amplitude refit of the BASELINE (A1). Convention identical to pilot finalists."""
    theta_map = json.load(open(os.path.join(C.STUDY, "out", "theta_map_wide.json")))["theta_map"]
    epkg = C.WP.load("A0_wide__enr")
    names = epkg.free_names
    th_survey = [float(theta_map[n]) for n in names]
    spec = {"cid": "A1", "ops": []}
    for fold in C.DEV_KEYS:
        pp = os.path.join(RPD, f"A1__{fold}.json")
        if os.path.exists(pp):
            print("resume-skip", pp)
            continue
        t0 = time.time()
        train_keys = [k for k in C.DEV_KEYS if k != fold]
        th_total, nlp = FIN.fit_fold_theta(epkg, train_keys, th_survey)
        fpkg = PL.enrich_mf(spec, th_total, names, f"A1__f_{fold}")
        s200, s25 = FIN.score_single_fold(fpkg, fold)
        C.assert_finite({"s200": s200, "s25": s25}, f"A1.{fold}")
        rec = {"cid": "A1", "fold": fold, "train_keys": train_keys,
               "theta_refit": [float(t) for t in th_total], "nlp": nlp,
               "exact_sub200_fold": s200, "exact_b200_500_fold": s25,
               "basis": "exact_at_theta_total",
               "spot_max_pct": float(fpkg.meta.get("spot_max_pct")),
               "wall_s": round(time.time() - t0, 1), "ts": C.now()}
        json.dump(rec, open(pp, "w"), indent=1)
        print(f"[A1/{fold}] refit sub200 {s200:+.4f} ({rec['wall_s']:.0f}s)", flush=True)
        C.flush_vault_guard(f"a1_refit_{fold}")


if __name__ == "__main__":
    cmd = sys.argv[1]
    {"baseline": PL.cmd_baseline, "specs_a": cmd_specs_a, "one": PL.cmd_one,
     "identity": cmd_identity, "a1_refit": cmd_a1_refit}[cmd]()
