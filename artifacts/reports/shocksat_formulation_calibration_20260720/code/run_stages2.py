#!/usr/bin/env python3
"""run_stages2 — exact scoring of the calibrated arm, random-prior control, refits, identifiability,
and the final collect. The continuous builder is monkeypatched over the pilot's menu-only op
(V2 proved bit-identity at menu values). All stages resumable.
"""
from __future__ import annotations
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C                                   # noqa: E402
import cbuild as CB                                   # noqa: E402

sys.path.insert(0, os.path.join(C.PILOT, "code"))
import pipeline as PL                                 # noqa: E402
import finalists as FIN                               # noqa: E402
import mfops as MO                                    # noqa: E402

MO.build_model_blocks = CB.build_model_blocks_cont    # continuous ts support (V2-gated)
RPD = os.path.join(C.MY_OUT, "refit_partials")
CALD = os.path.join(C.MY_OUT, "calib")
os.makedirs(RPD, exist_ok=True)
SEEDS = [20260720 + i for i in range(6)]
TS0 = CB.TS0


def _phi_spec(fold):
    phi = json.load(open(os.path.join(CALD, f"fold_{fold}", "phi.json")))
    ops = []
    for pid, br, ts in zip(phi["pids"], phi["br"], phi["ts_vals"]):
        ops.append({"op": "formulation", "pids": [int(pid)], "name": f"cal{pid}",
                    "br_scale": float(np.clip(br, 0.7, 1.4)), "ts_t": float(np.clip(ts, TS0, 5.0))})
    return {"cid": f"calib_{fold}", "track": "calibrated", "round": 0,
            "cls": "element_formulation", "ops": ops}, phi


def cmd_calib_score():
    for fold in C.DEV_KEYS:
        pp = os.path.join(C.PARTD, f"calib_{fold}.json")
        if os.path.exists(pp):
            print("resume-skip", pp)
            continue
        t0 = time.time()
        spec, phi = _phi_spec(fold)
        pkg, side = PL.build_theta1_pkg(spec, "calibrated")
        mech = PL.mech_check(spec, pkg, side)
        theta = PL.theta_map_cached(pkg)
        epkg = PL.enrich_mf(spec, theta, pkg.free_names, f"{spec['cid']}__xenr")
        s200, s25 = FIN.score_single_fold(epkg, fold)
        C.assert_finite({"s200": s200, "s25": s25}, f"calib.{fold}")
        rec = {"cid": spec["cid"], "fold": fold, "train_keys": phi["train_keys"],
               "phi_source": f"out/calib/fold_{fold}/phi.json",
               "br": phi["br"], "ts_vals": phi["ts_vals"],
               "basis": "exact_at_thetaMAP", "spot_max_pct": float(epkg.meta.get("spot_max_pct")),
               "exact_sub200_fold": s200, "exact_b200_500_fold": s25,
               "theta_map": [float(t) for t in theta], "mech": mech,
               "n_dof": side["n_dof"], "wall_s": round(time.time() - t0, 1), "ts": C.now()}
        json.dump(rec, open(pp, "w"), indent=1)
        print(f"[calib/{fold}] exact sub200 {s200:+.4f} ({rec['wall_s']:.0f}s)", flush=True)
        C.flush_vault_guard(f"calib_score_{fold}")


def cmd_calib_refit():
    tm = json.load(open(PL.TMAP))
    for fold in C.DEV_KEYS:
        pp = os.path.join(RPD, f"calib__{fold}.json")
        if os.path.exists(pp):
            print("resume-skip", pp)
            continue
        t0 = time.time()
        spec, phi = _phi_spec(fold)
        cid = spec["cid"]
        epkg = C.WP.load(f"{cid}__xenr")
        train_keys = phi["train_keys"]
        th_total, nlp = FIN.fit_fold_theta(epkg, train_keys, tm[cid]["theta"])
        fpkg = PL.enrich_mf(spec, th_total, tm[cid]["free_names"], f"{cid}__f")
        s200, s25 = FIN.score_single_fold(fpkg, fold)
        C.assert_finite({"s200": s200}, f"calib_refit.{fold}")
        rec = {"cid": cid, "fold": fold, "train_keys": train_keys,
               "theta_refit": [float(t) for t in th_total], "nlp": nlp,
               "basis": "exact_at_theta_total",
               "exact_sub200_fold": s200, "exact_b200_500_fold": s25,
               "spot_max_pct": float(fpkg.meta.get("spot_max_pct")),
               "wall_s": round(time.time() - t0, 1), "ts": C.now()}
        json.dump(rec, open(pp, "w"), indent=1)
        print(f"[calib_refit/{fold}] {s200:+.4f} ({rec['wall_s']:.0f}s)", flush=True)
        C.flush_vault_guard(f"calib_refit_{fold}")


def cmd_rprior_specs():
    regs = [int(p) for p in json.load(open(os.path.join(C.MY_OUT, "f0_verdict.json")))["region_set"]]
    pend = os.path.join(C.MY_OUT, "pending_specs")
    for i, seed in enumerate(SEEDS):
        cid = f"rprior_d{i}"
        p = os.path.join(pend, f"{cid}.json")
        if os.path.exists(p):
            continue
        rng = np.random.default_rng(seed)
        ops = []
        for pid in regs:
            br = float(np.clip(np.exp(rng.normal(0.0, 0.15)), 0.7, 1.4))
            ts = float(rng.uniform(TS0, 5.0))
            ops.append({"op": "formulation", "pids": [pid], "name": f"rp{i}_{pid}",
                        "br_scale": br, "ts_t": ts})
        json.dump({"cid": cid, "track": "random_prior", "round": 0, "seed": seed, "ops": ops,
                   "rationale": "control (iii): parameters drawn from the priors"},
                  open(p, "w"), indent=1)
        print("spec written:", cid)
    C.flush_vault_guard("rprior_specs")


def cmd_rprior_refit():
    rows = []
    for i in range(6):
        p = os.path.join(C.PARTD, f"rprior_d{i}.json")
        r = json.load(open(p))
        if not r.get("dud"):
            rows.append(r)
    best = max(rows, key=lambda r: r["exact_sub200"])
    spec = json.load(open(os.path.join(C.MY_SPECD, f"{best['cid']}.json")))
    spec["cls"] = "element_formulation"
    tm = json.load(open(PL.TMAP))
    for fold in C.DEV_KEYS:
        pp = os.path.join(RPD, f"rprior_best__{fold}.json")
        if os.path.exists(pp):
            continue
        t0 = time.time()
        train_keys = [k for k in C.DEV_KEYS if k != fold]
        epkg = C.WP.load(best["enriched_pkg"])
        th_total, nlp = FIN.fit_fold_theta(epkg, train_keys, best["theta_map"])
        fpkg = PL.enrich_mf(spec, th_total, tm[best["cid"]]["free_names"],
                            f"{best['cid']}__f_{fold}")
        s200, s25 = FIN.score_single_fold(fpkg, fold)
        C.assert_finite({"s200": s200}, f"rprior_refit.{fold}")
        rec = {"cid": best["cid"], "fold": fold, "train_keys": train_keys,
               "basis": "exact_at_theta_total", "exact_sub200_fold": s200,
               "exact_b200_500_fold": s25, "nlp": nlp,
               "spot_max_pct": float(fpkg.meta.get("spot_max_pct")),
               "wall_s": round(time.time() - t0, 1), "ts": C.now()}
        json.dump(rec, open(pp, "w"), indent=1)
        print(f"[rprior_refit/{fold}] {s200:+.4f}", flush=True)
        C.flush_vault_guard(f"rprior_refit_{fold}")


def cmd_identgate():
    """Strain-energy fractions per region split block + FIM eigen-decomposition at the fold-1 MAP."""
    import jax
    import calibrate as CAL
    jnp = CAL._jax_setup()
    fold = "m_xpos_990x"
    fw = CAL.make_forward(fold)
    phi_rec = json.load(open(os.path.join(CALD, f"fold_{fold}", "phi.json")))
    R = len(fw["pids"])
    phi = jnp.asarray(phi_rec["br"] + phi_rec["ts_vals"])
    f, Q = fw["modes"](phi)
    b = np.load(CAL.BASISP, allow_pickle=True)
    p = np.load(CAL.PROJP, allow_pickle=True)
    lam = np.asarray(b["lam_el"])
    fr = np.asarray(f)
    Qn = np.asarray(Q)
    se = {}
    lam_new = (2 * np.pi * fr) ** 2
    for j, pid in enumerate(fw["pids"]):
        for tag in ("Ab", "As"):
            A = np.asarray(p[f"{tag}_{pid}"])
            frac = np.einsum("ij,jk,ki->i", Qn.T, A, Qn) / lam_new
            se[f"{tag}_{pid}"] = {"max_frac": float(np.max(np.abs(frac[fr <= 200.0]))),
                                  "mean_frac_sub200": float(np.mean(np.abs(frac[fr <= 200.0])))}
    train_keys = phi_rec["train_keys"]

    def resid_vec(z):
        ph = CAL._pack(z, R, jnp)
        outs = []
        for dk in train_keys:
            lp = fw["logH_rows"](ph, dk)
            r = fw["data"][dk]["ym"] - lp
            outs.append((r - jnp.mean(r)).ravel())
        return jnp.concatenate(outs) / CAL.SIG_E
    z = jnp.asarray(phi_rec["z"])
    J = np.asarray(jax.jacfwd(resid_vec)(z))
    FIM = J.T @ J
    w, V = np.linalg.eigh(FIM)
    prior_prec = 1.0 / CAL.SIG_BR ** 2
    n_above = int((w > prior_prec).sum())
    out = {"fold": fold, "strain_energy_fracs": se,
           "fim": {"eigenvalues": w.tolist(), "n_dims": len(w),
                   "prior_precision_br": prior_prec,
                   "n_combos_above_prior_precision": n_above,
                   "strongest_combo": V[:, -1].tolist(), "weakest_combo": V[:, 0].tolist(),
                   "param_order": [f"lnbr_{p}" for p in fw["pids"]] + [f"zts_{p}" for p in fw["pids"]]},
           "caveat": "LOCAL FIM at the fold-1 MAP at the realized sigma_e floor; local stiffness "
                     "does NOT certify global identification (D17).", "ts": C.now()}
    json.dump(out, open(os.path.join(C.MY_OUT, "identifiability.json"), "w"), indent=1)
    print(f"identgate: {n_above}/{len(w)} combos above prior precision", flush=True)
    C.flush_vault_guard("identgate")


def _fold_map(d):
    return {k: float(d[k]) for k in C.DEV_KEYS}


def cmd_collect():
    A1_sub = C.A1_FOLDS
    a1t = json.load(open(os.path.join(C.CARD_A, "out", "verdicts_final.json")))["arms_bands_table"]["A1"]
    A1_b25 = a1t["b200_500"]["folds"]
    pil_mr2 = json.load(open(os.path.join(C.PILOT, "out", "partials", "mr2_elem5.json")))
    pil_fin = json.load(open(os.path.join(C.PILOT, "out", "finalists.json")))
    mr2_fin = next(x for x in pil_fin["finalists"] if x["cid"] == "mr2_elem5")
    arms = {}
    arms["A1"] = {"standard": {"sub200_folds": A1_sub, "b200_500_folds": A1_b25,
                               "provenance": "study exact_freeze_scores (pinned, read-only)"},
                  "refit": {"sub200_folds": {}, "b200_500_folds": {}}}
    for fold in C.DEV_KEYS:
        r = json.load(open(os.path.join(RPD, f"A1__{fold}.json")))
        arms["A1"]["refit"]["sub200_folds"][fold] = r["exact_sub200_fold"]
        arms["A1"]["refit"]["b200_500_folds"][fold] = r["exact_b200_500_fold"]
    arms["mr2_elem5"] = {
        "standard": {"sub200_folds": pil_mr2["exact_folds"],
                     "b200_500_folds": pil_mr2["exact_folds_b200_500"],
                     "provenance": "pilot partials (pinned, read-only; identity re-score passed)"},
        "refit": {"sub200_folds": {x["fold"]: x["exact_sub200_fold"] for x in mr2_fin["per_fold"]},
                  "b200_500_folds": {x["fold"]: x["exact_b200_500_fold"] for x in mr2_fin["per_fold"]}}}
    cs, cr = {}, {}
    cs25, cr25 = {}, {}
    for fold in C.DEV_KEYS:
        r = json.load(open(os.path.join(C.PARTD, f"calib_{fold}.json")))
        cs[fold] = r["exact_sub200_fold"]; cs25[fold] = r["exact_b200_500_fold"]
        r = json.load(open(os.path.join(RPD, f"calib__{fold}.json")))
        cr[fold] = r["exact_sub200_fold"]; cr25[fold] = r["exact_b200_500_fold"]
    arms["calibrated"] = {"standard": {"sub200_folds": cs, "b200_500_folds": cs25},
                          "refit": {"sub200_folds": cr, "b200_500_folds": cr25}}
    draws = []
    for i in range(6):
        r = json.load(open(os.path.join(C.PARTD, f"rprior_d{i}.json")))
        draws.append({"cid": r["cid"], "seed": SEEDS[i], "dud": bool(r.get("dud")),
                      "exact_sub200": r.get("exact_sub200"),
                      "exact_b200_500": r.get("exact_b200_500"),
                      "sub200_folds": r.get("exact_folds"),
                      "b200_500_folds": r.get("exact_folds_b200_500")})
    ok = [d for d in draws if not d["dud"]]
    best = max(ok, key=lambda d: d["exact_sub200"])
    rb, rb25 = {}, {}
    for fold in C.DEV_KEYS:
        r = json.load(open(os.path.join(RPD, f"rprior_best__{fold}.json")))
        rb[fold] = r["exact_sub200_fold"]; rb25[fold] = r["exact_b200_500_fold"]
    arms["random_prior"] = {"seeds": SEEDS, "draws": draws, "n_ok": len(ok),
                            "best_cid": best["cid"],
                            "standard_best": {"sub200_folds": best["sub200_folds"],
                                              "b200_500_folds": best["b200_500_folds"]},
                            "standard_mean_sub200": float(np.mean([d["exact_sub200"] for d in ok])),
                            "refit_best": {"sub200_folds": rb, "b200_500_folds": rb25}}
    f0ctrl = json.load(open(os.path.join(C.PARTD, "f0ctrl_p203.json")))
    table = {"arms": arms, "f0_control_region": {
                 "cid": "f0ctrl_p203", "exact_sub200": f0ctrl.get("exact_sub200"),
                 "sub200_folds": f0ctrl.get("exact_folds"), "dud": bool(f0ctrl.get("dud"))},
             "band_defs": {"sub200": "45-200 Hz", "b200_500": "200-500 Hz"},
             "score": "P1' exact-basis LODO (quantity_contracts.md)", "generated": C.now()}
    json.dump(table, open(os.path.join(C.MY_OUT, "results_table.json"), "w"), indent=1)

    def stats(xf, yf):
        d = [xf[k] - yf[k] for k in C.DEV_KEYS]
        m = float(np.mean(d)); se = float(np.std(d, ddof=1) / 2.0)
        return m, se, [float(x) for x in d]

    m1, se1, d1 = stats(cs, A1_sub)
    m1r, se1r, d1r = stats(cr, A1_sub)
    m2, se2, d2 = stats(cs, arms["mr2_elem5"]["standard"]["sub200_folds"])
    m2r, se2r, d2r = stats(cr, arms["mr2_elem5"]["refit"]["sub200_folds"])
    mbp, sebp, dbp = stats(cs, best["sub200_folds"])
    m4, se4, d4 = stats(cs25, A1_b25)
    m4r, se4r, d4r = stats(cr25, A1_b25)
    f0 = json.load(open(os.path.join(C.MY_OUT, "f0_verdict.json")))
    nd = json.load(open(os.path.join(C.MY_OUT, "nuts_diagnostics.json")))
    any_fail = any(not a["converged"] for a in nd["attempts"])
    sampler_status = "YELLOW" if any_fail else "GREEN"
    v = {"F0": {"verdict": f0["verdict"], "summary": f0["summary"], "ts": f0["ts"]},
         "F1": {"met": bool(m1 >= 0.05 and m1 >= 2 * se1), "delta_mean": m1, "delta_se": se1,
                "per_fold": d1, "rule": ">= +0.05 AND >= 2x paired-fold-SE vs A1, standard, sub-200"},
         "F2": {"met": bool(m2 >= 0.0), "delta_mean": m2, "delta_se": se2, "per_fold": d2,
                "refit_delta_mean": m2r, "refit_delta_se": se2r, "refit_per_fold": d2r,
                "vs_best_prior_draw": {"delta_mean": mbp, "delta_se": sebp, "per_fold": dbp,
                                       "beats_prior_draws": bool(mbp >= 0.0)},
                "rule": "calibrated >= mr2_elem5 paired (standard); prior-draw control reported here"},
         "F3": {"met": bool(m1r >= 0.05 and m1r >= 2 * se1r), "delta_mean": m1r, "delta_se": se1r,
                "per_fold": d1r, "rule": "same bar as F1 under the per-fold amplitude-refit convention"},
         "F4": {"b200_500_standard": {"delta_vs_A1_mean": m4, "delta_se": se4, "per_fold": d4},
                "b200_500_refit": {"delta_vs_A1_mean": m4r, "delta_se": se4r, "per_fold": d4r},
                "rule": "no bar; report only"},
         "sampler_status": sampler_status,
         "nuts": nd["attempts"][-1],
         "delivery_recommendation": f0["delivery_recommendation"],
         "generated": C.now()}
    C.assert_finite(v["F1"], "F1"); C.assert_finite(v["F2"], "F2")
    C.assert_finite(v["F3"], "F3"); C.assert_finite(v["F4"], "F4")
    json.dump(v, open(os.path.join(C.MY_OUT, "verdicts.json"), "w"), indent=1)
    print(json.dumps({k: v[k] for k in ("F1", "F2", "F3")}, indent=1))
    C.flush_vault_guard("collect")


if __name__ == "__main__":
    {"calib_score": cmd_calib_score, "calib_refit": cmd_calib_refit,
     "rprior_specs": cmd_rprior_specs, "one": PL.cmd_one, "rprior_refit": cmd_rprior_refit,
     "identgate": cmd_identgate, "collect": cmd_collect}[sys.argv[1]]()
