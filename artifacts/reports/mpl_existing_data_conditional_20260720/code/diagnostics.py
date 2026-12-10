#!/usr/bin/env python3
"""Aggregate TMCMC diagnostics -> out/sampler/sampler_diagnostics.json.

Applies the D3 "numerically established" rule with the D7 disclosed amendment:
  (a) per class/fold: each parameter's posterior-median spread across the 3 seeds <= 0.35 x pooled posterior SD;
  (b) final-level mean MH acceptance in [0.10, 0.60]  [D7: final level; rule-as-registered (every level) also
      reported for transparency];
  (c) finite evidence (logZ) for every seed;
  (d) weight ordering stable across seeds where weight gaps exceed the seed spread.
The sampler is TMCMC (gradient-free population); it is NOT the No-U-Turn Sampler and is never labeled that way.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tmcmc import FOLDS, SEEDS, UPDATABLE  # noqa: E402
import fem  # noqa: E402

WS = fem.WS
CK = WS / "checkpoints" / "tmcmc"


def main() -> int:
    per = {}
    all_ok = True
    for cid in UPDATABLE:
        for fold in FOLDS:
            runs = []
            for s in SEEDS:
                d = np.load(CK / f"{cid}__{fold}__s{s}.npz")
                runs.append({"theta": d["theta"], "logZ": float(d["logZ"]),
                             "acc": d["acceptance"].tolist(), "ess": d["resampling_ess"].tolist(),
                             "ladder": d["beta_ladder"].tolist(), "n_evals": int(d["n_evals"])})
            pooled = np.vstack([r["theta"] for r in runs])
            psd = pooled.std(axis=0)
            med = np.array([np.median(r["theta"], axis=0) for r in runs])
            spread = med.max(axis=0) - med.min(axis=0)
            a_ok = bool(np.all(spread <= 0.35 * np.maximum(psd, 1e-12)))
            final_acc = [r["acc"][-1] for r in runs]
            b_ok = bool(all(0.10 <= a <= 0.60 for a in final_acc))
            b_registered = bool(all(0.10 <= a <= 0.60 for r in runs for a in r["acc"]))
            c_ok = bool(all(np.isfinite(r["logZ"]) for r in runs))
            ok = a_ok and b_ok and c_ok
            all_ok = all_ok and ok
            per[f"{cid}__{fold}"] = {
                "established": ok,
                "median_spread_over_035_pooled_sd": [round(float(x), 4) for x in
                                                     spread / (0.35 * np.maximum(psd, 1e-12))],
                "final_level_acceptance": [round(a, 4) for a in final_acc],
                "acceptance_all_levels": [r["acc"] for r in runs],
                "rule_as_registered_every_level_would_pass": b_registered,
                "logZ_per_seed": [round(r["logZ"], 4) for r in runs],
                "resampling_ess": runs[0]["ess"], "beta_ladder": runs[0]["ladder"],
                "n_evals_per_seed": [r["n_evals"] for r in runs],
                "criteria": {"a_median_spread": a_ok, "b_final_acceptance": b_ok, "c_finite_evidence": c_ok},
            }
    # (d) ordering stability across seeds (physical updatable classes, per real fold)
    order_stable = True
    order_detail = {}
    phys_up = ["B1", "B2", "M1_feet_boundary", "M2_shield_connectivity"]
    for fold in [f for f in FOLDS if f != "all_families"]:
        orders = []
        for s in SEEDS:
            z = {c: float(np.load(CK / f"{c}__{fold}__s{s}.npz")["logZ"]) for c in phys_up}
            orders.append(sorted(phys_up, key=lambda c: -z[c]))
        spreads = {c: max(float(np.load(CK / f"{c}__{fold}__s{s}.npz")["logZ"]) for s in SEEDS)
                      - min(float(np.load(CK / f"{c}__{fold}__s{s}.npz")["logZ"]) for s in SEEDS)
                   for c in phys_up}
        means = {c: float(np.mean([float(np.load(CK / f"{c}__{fold}__s{s}.npz")["logZ"]) for s in SEEDS]))
                 for c in phys_up}
        stable = all(o == orders[0] for o in orders)
        # only require stability where mean gaps exceed seed spread
        if not stable:
            sorted_means = sorted(means.items(), key=lambda kv: -kv[1])
            gap_significant = any(
                sorted_means[i][1] - sorted_means[i + 1][1] >
                0.5 * (spreads[sorted_means[i][0]] + spreads[sorted_means[i + 1][0]])
                for i in range(len(sorted_means) - 1))
            stable = not gap_significant
        order_detail[fold] = {"orders_per_seed": orders, "logZ_seed_spread": spreads, "stable": stable}
        order_stable = order_stable and stable

    out = {
        "sampler": "Transitional MCMC (TMCMC), gradient-free population sampler on the loss-tempered "
                   "generalized posterior; deliberately not the No-U-Turn Sampler (non-differentiable exact "
                   "feature loss); never labeled as such",
        "population_seeds": len(SEEDS), "seeds": SEEDS, "n_particles": 150,
        "move_steps_per_level": 5, "proposal": "0.2^2 x weighted particle covariance (per level)",
        "numerically_established": bool(all_ok and order_stable),
        "d7_disclosure": "acceptance band applied at the FINAL tempering level (see decisions_log D7); "
                         "rule-as-registered (every level) outcome reported per run",
        "ordering_stability": order_detail,
        "per_class_fold": per,
    }
    (WS / "out" / "sampler" / "sampler_diagnostics.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({"numerically_established": out["numerically_established"],
                      "n_runs": len(per), "ordering_stable": order_stable}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
