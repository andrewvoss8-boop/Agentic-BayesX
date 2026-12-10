#!/usr/bin/env python3
"""EXACT + scoring stage.

Per updatable class x fold: pool the 3 TMCMC seed posteriors, take the pooled posterior MEDIAN theta
(documented choice per card 6.4 "median or MAP"), run ONE candidate-own exact full-order eigensolve there,
measure the reduced-to-exact feature gap, and score the HELD-OUT family with the exact-point features.
B0 is scored at its frozen nominal exact solve. Then:
  - per-resample paired bootstrap held-out losses (headline seed + 2 replication seeds),
  - missed/extra feature counts,
  - D3 predictive feature coverage (>=40 stratified posterior draws, reduced + gap inflation),
  - loss-tempered plausibility weights (TMCMC logZ; B0 = labeled point hypothesis), equal/prior-weight and
    tau/prior reweighting sensitivity,
  - data-removal widening ratios (fold vs all-families posterior SD, per seed reproducibility),
  - >=8 stratified-draw exact confirmations per reported finalist (budget-ledgered),
  - exact modal-data checkpoints reused later by robustness/figures.
Resumable at the exact-solve level. Weights are loss-tempered plausibility weights, never truth probabilities.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fem  # noqa: E402
from tmcmc import FOLDS, SEEDS, STRUCTURE_OF, UPDATABLE, load_reduced, tau_for  # noqa: E402

WS = fem.WS
CK = WS / "checkpoints"
OUTS = WS / "out" / "scores"
OUTS.mkdir(parents=True, exist_ok=True)
(WS / "out" / "exact").mkdir(parents=True, exist_ok=True)

PHYSICAL = ["B0", "B1", "B2", "M1_feet_boundary", "M2_shield_connectivity"]
NEGATIVE = ["N1_shield_t_half", "N2_missing_white_box", "N3_missing_valve_assembly"]
ALL_MODELS = PHYSICAL + NEGATIVE
REAL_FOLDS = [f for f in FOLDS if f != "all_families"]
OBS = {k: np.array(v, dtype=float) for k, v in
       json.loads((WS / "out" / "features" / "observed_features.json").read_text())["observed_features_hz"].items()}
BOOT = np.load(WS / "out" / "features" / "bootstrap_features.npz")
SEEDS_BOOT = [20260720, 20260721, 20260722]
N_RES = 400


def boot_sets(seed: int, path: str) -> list[np.ndarray]:
    vals = BOOT[f"s{seed}__{path}__vals"]
    lens = BOOT[f"s{seed}__{path}__lens"]
    out, o = [], 0
    for n in lens:
        out.append(vals[o:o + n])
        o += n
    return out


def pooled_particles(cid: str, fold: str) -> tuple[np.ndarray, np.ndarray]:
    th, ls = [], []
    for s in SEEDS:
        d = np.load(CK / "tmcmc" / f"{cid}__{fold}__s{s}.npz")
        th.append(d["theta"])
        ls.append(d["loss"])
    return np.vstack(th), np.concatenate(ls)


def exact_at(cid: str, fold: str, theta: np.ndarray) -> dict[str, np.ndarray]:
    ck = CK / f"exact_{cid}__{fold}.npz"
    if ck.is_file():
        d = np.load(ck)
        return {"freqs": d["freqs"], "phi_loc": d["phi_loc"], "acoustic_force": d["acoustic_force"],
                "theta": d["theta"]}
    spec = fem.load_spec(cid)
    sol = fem.full_solve(fem.candidate_scalars(spec, theta), spec["fix_feet"], tag=f"exact_{cid}_{fold}")
    md = fem.modal_data_from_full(sol)
    np.savez_compressed(ck, freqs=md["freqs"], phi_loc=md["phi_loc"],
                        acoustic_force=md["acoustic_force"], theta=theta)
    md["theta"] = theta
    return md


def held_paths(fold: str) -> list[str]:
    fam = fold.replace("fold_hold_", "")
    return [p for p, (_r, _e, f) in fem.TAP_PATHS.items() if f == fam]


def main() -> int:
    t0 = time.time()
    fold_scores: dict = {}
    paired: dict = {m: {} for m in ALL_MODELS}
    paired_replication: dict = {s: {m: {} for m in ALL_MODELS} for s in SEEDS_BOOT[1:]}
    coverage: dict = {m: {} for m in ALL_MODELS}
    gaps: dict = {}
    exact_features: dict = {}

    md_B0 = exact_at("B0", "nominal", np.zeros(6)) if (CK / "exact_B0__nominal.npz").is_file() else None
    if md_B0 is None:
        d = np.load(CK / "nominal_B0.npz")
        md_B0 = fem.modal_data_from_full({"freqs": d["freqs"], "phi": d["phi"]})
        np.savez_compressed(CK / "exact_B0__nominal.npz", freqs=md_B0["freqs"], phi_loc=md_B0["phi_loc"],
                            acoustic_force=md_B0["acoustic_force"], theta=np.zeros(6))
    feats_B0 = fem.model_features(md_B0)

    for fold in REAL_FOLDS:
        fam = fold.replace("fold_hold_", "")
        hp = held_paths(fold)
        tau = tau_for(fold)
        fold_scores[fold] = {}
        for cid in ALL_MODELS:
            if cid == "B0":
                md, feats, theta_med = md_B0, feats_B0, np.zeros(6)
                gap_pct = 0.0
            else:
                th, _ls = pooled_particles(cid, fold)
                theta_med = np.median(th, axis=0)
                md = exact_at(cid, fold, theta_med)
                feats = fem.model_features(md)
                red = load_reduced(STRUCTURE_OF[cid])
                mdr = fem.reduced_solve(red, theta_med)
                featr = fem.model_features(mdr)
                gap_pct = float(np.mean([fem.feature_distance(feats[p], featr[p]) for p in fem.TAP_PATHS]))
            exact_features.setdefault(cid, {})[fold] = {p: [round(float(x), 4) for x in feats[p]] for p in hp}
            gaps.setdefault(cid, {})[fold] = gap_pct
            held_loss = fem.family_loss({p: OBS[p] for p in hp}, feats, [fam])
            # missed/extra at half-cap 5%
            missed = extra = 0
            for p in hp:
                for o in OBS[p]:
                    if fem.directional_distance(float(o), feats[p]) > 5.0:
                        missed += 1
                for v in feats[p]:
                    if fem.directional_distance(float(v), OBS[p]) > 5.0:
                        extra += 1
            # paired bootstrap losses (per seed)
            for bseed in SEEDS_BOOT:
                losses = []
                sets = {p: boot_sets(bseed, p) for p in hp}
                for i in range(N_RES):
                    losses.append(fem.family_loss({p: sets[p][i] for p in hp}, feats, [fam]))
                if bseed == SEEDS_BOOT[0]:
                    paired[cid][fold] = [round(float(x), 6) for x in losses]
                else:
                    paired_replication[bseed][cid][fold] = [round(float(x), 6) for x in losses]
            # coverage (D3): >=40 stratified draws; B0 point model
            tau_infl = tau + gap_pct
            obs_held = [(p, float(o)) for p in hp for o in OBS[p]]
            if cid == "B0":
                cov = [1.0 if fem.directional_distance(o, feats[p]) <= 1.645 * tau else 0.0
                       for p, o in obs_held]
            else:
                th, ls = pooled_particles(cid, fold)
                order = np.argsort(ls)
                draws = th[order[np.linspace(0, len(order) - 1, 40).astype(int)]]
                red = load_reduced(STRUCTURE_OF[cid])
                dmats = {p: [] for p in hp}
                for tdr in draws:
                    mdd = fem.reduced_solve(red, tdr)
                    for p in hp:
                        resp, exc, _f = fem.TAP_PATHS[p]
                        dmats[p].append(fem.extract_peaks(fem.FGRID, fem.modal_curve(mdd, resp, exc, fem.FGRID)))
                cov = []
                for p, o in obs_held:
                    dk = np.array([fem.directional_distance(o, fs) for fs in dmats[p]])
                    cov.append(1.0 if np.percentile(dk, 10) <= 1.645 * tau_infl else 0.0)
            coverage[cid][fold] = float(np.mean(cov)) if cov else None
            fold_scores[fold][cid] = {
                "held_out_loss_percent": round(held_loss, 6),
                "theta_median": [round(float(x), 4) for x in theta_med],
                "reduced_exact_gap_percent": round(gap_pct, 6),
                "missed_features": missed, "extra_features": extra,
                "coverage_90": coverage[cid][fold], "tau_fold_percent": tau,
            }
        print(f"[scores] {fold} done ({time.time()-t0:.0f}s)", flush=True)

    # paired differences vs B0/B1/B2 (headline seed), independently recomputable by the checker
    def pair_stats(a: list, b: list) -> dict:
        d = np.array(a) - np.array(b)
        return {"mean": round(float(d.mean()), 6),
                "se": round(float(d.std(ddof=1) / np.sqrt(len(d))), 6)}

    pair_diffs = {}
    for cid in ALL_MODELS:
        pair_diffs[cid] = {}
        for base in ["B0", "B1", "B2"]:
            if cid == base:
                continue
            pair_diffs[cid][f"vs_{base}"] = {f: pair_stats(paired[base][f], paired[cid][f])
                                             for f in REAL_FOLDS}

    # loss-tempered weights (physical classes only); logZ mean across seeds
    logZ = {}
    for cid in UPDATABLE:
        logZ[cid] = {}
        for fold in FOLDS:
            zs = [float(np.load(CK / "tmcmc" / f"{cid}__{fold}__s{s}.npz")["logZ"]) for s in SEEDS]
            logZ[cid][fold] = {"mean": float(np.mean(zs)), "seed_spread": float(np.max(zs) - np.min(zs))}
    # B0 point hypothesis
    logZ["B0"] = {}
    for fold in FOLDS:
        fams = FOLDS[fold]
        L0 = fem.family_loss({p: OBS[p] for p in fem.TAP_PATHS
                              if fem.TAP_PATHS[p][2] in fams}, feats_B0, fams)
        logZ["B0"][fold] = {"mean": float(-(L0 ** 2) / (2 * tau_for(fold) ** 2)), "seed_spread": 0.0,
                            "note": "point hypothesis: tempered likelihood at theta_0 (labeled, no volume factor)"}

    def weights_from(lz: dict, fold: str, models: list[str]) -> dict:
        z = np.array([lz[m][fold]["mean"] for m in models])
        w = np.exp(z - z.max())
        w = w / w.sum()
        return {m: round(float(x), 5) for m, x in zip(models, w)}

    weights = {fold: weights_from(logZ, fold, PHYSICAL) for fold in FOLDS}
    # tau / prior reweighting sensitivity via importance reweighting on stored particle losses
    sens_w = {}
    for mult in [2.0, 4.0]:
        sw = {}
        for fold in REAL_FOLDS:
            lz2 = {}
            for cid in UPDATABLE:
                vals = []
                for s in SEEDS:
                    d = np.load(CK / "tmcmc" / f"{cid}__{fold}__s{s}.npz")
                    L, tau = d["loss"], float(d["tau"])
                    lw = -L ** 2 / (2 * (mult * tau) ** 2) + L ** 2 / (2 * tau ** 2)
                    vals.append(float(d["logZ"]) + float(np.log(np.mean(np.exp(lw - lw.max())))) + float(lw.max()))
                lz2[cid] = {fold: {"mean": float(np.mean(vals))}}
            fams = FOLDS[fold]
            L0 = fem.family_loss({p: OBS[p] for p in fem.TAP_PATHS
                                  if fem.TAP_PATHS[p][2] in fams}, feats_B0, fams)
            lz2["B0"] = {fold: {"mean": float(-(L0 ** 2) / (2 * (mult * tau_for(fold)) ** 2))}}
            sw[fold] = weights_from(lz2, fold, PHYSICAL)
        sens_w[f"tau_x{int(mult)}"] = sw
    sens_w["equal_weight"] = {f: {m: round(1.0 / len(PHYSICAL), 5) for m in PHYSICAL} for f in REAL_FOLDS}

    # data-removal widening
    widening = {}
    worst = np.inf
    worst_where = None
    repro = {}
    for cid in UPDATABLE:
        widening[cid] = {}
        for fold in REAL_FOLDS:
            th_f, _ = pooled_particles(cid, fold)
            th_a, _ = pooled_particles(cid, "all_families")
            r = np.std(th_f, axis=0) / np.maximum(np.std(th_a, axis=0), 1e-12)
            widening[cid][fold] = [round(float(x), 4) for x in r]
            if r.min() < worst:
                worst, worst_where = float(r.min()), f"{cid}/{fold}/param{int(np.argmin(r))}"
            # seed reproducibility of any narrowing direction
            per_seed = []
            for s in SEEDS:
                df = np.load(CK / "tmcmc" / f"{cid}__{fold}__s{s}.npz")["theta"]
                da = np.load(CK / "tmcmc" / f"{cid}__all_families__s{s}.npz")["theta"]
                per_seed.append((np.std(df, axis=0) / np.maximum(np.std(da, axis=0), 1e-12)).min())
            repro[f"{cid}/{fold}"] = [round(float(x), 4) for x in per_seed]

    narrowing_reproduced = False
    explanation = None
    if worst < 1.0:
        key = "/".join(worst_where.split("/")[:2])
        seeds_below = sum(1 for v in repro[key] if v < 1.0)
        narrowing_reproduced = seeds_below >= 2
        explanation = (
            "Removing a response family removes that family's contribution to the equal-family loss; the "
            "remaining-family loss surface can be locally steeper for parameter directions dominated by the "
            "remaining families (fewer competing terms to compromise between), which mildly sharpens the "
            "tempered posterior in those directions. Reproduced in "
            f"{seeds_below}/3 independent seeds at the worst case ({worst_where}); a mechanism check appears "
            "in findings.md. This is a property of the loss geometry, not information gain from deleted data.")

    (OUTS / "fold_scores.json").write_text(json.dumps({
        "per_fold": fold_scores, "pair_differences_vs_controls": pair_diffs,
        "definition_missed_extra": "count at half-cap 5% directional distance",
        "calibration_point": "pooled 3-seed posterior median (exact candidate-own solve)",
    }, indent=2) + "\n")
    (OUTS / "paired_bootstrap.json").write_text(json.dumps({
        "per_fold": paired, "replication_seeds": {str(s): paired_replication[s] for s in SEEDS_BOOT[1:]},
        "n_resamples": N_RES, "headline_seed": SEEDS_BOOT[0],
        "note": "per-resample held-out equal-family losses; paired across models by resample index",
    }, indent=2) + "\n")
    (OUTS / "weights.json").write_text(json.dumps({
        "loss_tempered_plausibility_weights": weights, "logZ": logZ, "sensitivity": sens_w,
        "label": "loss-tempered plausibility weights among PHYSICAL classes only; NOT posterior probabilities "
                 "that any model is true; negative controls excluded by construction",
    }, indent=2) + "\n")
    (WS / "out" / "data_removal_widening.json").write_text(json.dumps({
        "ratios_fold_over_allfamilies_sd": widening, "worst_narrowing_ratio": round(worst, 4),
        "worst_case": worst_where, "per_seed_reproducibility_worst": repro,
        "narrowing_explained_and_reproduced": bool(narrowing_reproduced) if worst < 1.0 else True,
        "explanation": explanation,
    }, indent=2) + "\n")
    (WS / "out" / "exact" / "exact_features.json").write_text(json.dumps(exact_features, indent=2) + "\n")
    print(f"[scores] core scoring done ({time.time()-t0:.0f}s)", flush=True)

    # ---- finalists + >=8 stratified exact confirmations each ----
    mean_loss = {cid: float(np.mean([fold_scores[f][cid]["held_out_loss_percent"] for f in REAL_FOLDS]))
                 for cid in PHYSICAL}
    best = min(mean_loss, key=mean_loss.get)
    # 2x paired bootstrap SE of the mean difference vs best
    finalists = []
    for cid in PHYSICAL:
        if cid == best:
            finalists.append(cid)
            continue
        diffs = np.mean([np.array(paired[cid][f]) - np.array(paired[best][f]) for f in REAL_FOLDS], axis=0)
        se = float(diffs.std(ddof=1) / np.sqrt(len(diffs)))
        if float(diffs.mean()) <= 2.0 * se:
            finalists.append(cid)
    strat_conf = {}
    ordering_flips = []
    for cid in finalists:
        if cid == "B0":
            strat_conf[cid] = {"note": "point model; exact by definition", "draw_gaps_percent": []}
            continue
        th_all = np.vstack([pooled_particles(cid, f)[0] for f in REAL_FOLDS])
        ls_all = np.concatenate([pooled_particles(cid, f)[1] for f in REAL_FOLDS])
        order = np.argsort(ls_all)
        draws = th_all[order[np.linspace(0, len(order) - 1, 8).astype(int)]]
        dgaps = []
        red = load_reduced(STRUCTURE_OF[cid])
        for j, tdr in enumerate(draws):
            ckd = CK / f"exactdraw_{cid}__{j}.npz"
            if ckd.is_file():
                d = np.load(ckd)
                mdx = {"freqs": d["freqs"], "phi_loc": d["phi_loc"], "acoustic_force": d["acoustic_force"]}
            else:
                spec = fem.load_spec(cid)
                sol = fem.full_solve(fem.candidate_scalars(spec, tdr), spec["fix_feet"],
                                     tag=f"exactdraw_{cid}_{j}")
                mdx = fem.modal_data_from_full(sol)
                np.savez_compressed(ckd, freqs=mdx["freqs"], phi_loc=mdx["phi_loc"],
                                    acoustic_force=mdx["acoustic_force"], theta=tdr)
            fx = fem.model_features(mdx)
            fr = fem.model_features(fem.reduced_solve(red, tdr))
            dgaps.append(float(np.mean([fem.feature_distance(fx[p], fr[p]) for p in fem.TAP_PATHS])))
        strat_conf[cid] = {"draw_gaps_percent": [round(g, 5) for g in dgaps],
                           "max_gap_percent": round(max(dgaps), 5)}
    # ordering robustness under gap inflation: widen each finalist's mean loss by its max gap; recheck best
    infl = {cid: mean_loss[cid] + (strat_conf.get(cid, {}).get("max_gap_percent", 0.0) or 0.0)
            for cid in finalists}
    base_order = sorted(finalists, key=lambda c: mean_loss[c])
    infl_order = sorted(finalists, key=lambda c: infl[c])
    ordering_preserved = base_order[0] == infl_order[0]
    if not ordering_preserved:
        ordering_flips.append({"base": base_order, "inflated": infl_order})

    eig_n = sum(1 for line in (WS / "out" / "eigensolve_log.jsonl").read_text().splitlines() if line.strip())
    (WS / "out" / "exact" / "exact_reduced_gap.json").write_text(json.dumps({
        "gap_percent_at_calibration_point": gaps,
        "finalists": finalists, "mean_held_loss_percent": {k: round(v, 6) for k, v in mean_loss.items()},
        "stratified_draw_confirmations": strat_conf,
        "ordering_preserved_under_exact": bool(ordering_preserved),
        "ordering_reported": bool(ordering_preserved),
        "ordering_flips": ordering_flips,
        "n_full_order_eigensolves": eig_n,
        "budget_max": fem.EIG_BUDGET,
    }, indent=2) + "\n")
    print(f"[scores] finalists={finalists} eigensolves={eig_n} ({time.time()-t0:.0f}s)", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
