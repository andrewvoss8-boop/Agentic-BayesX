#!/usr/bin/env python3
"""Identifiability: sensitivity Fisher information at the realized discrepancy floor + finite perturbations.

FIM = J^T Sigma^-1 J per outer fold, where
  J: sensitivity of the TRAINING-fold model transfer features (B0 exact features, matched to their nearest
     modes) with respect to the six log stiffness multipliers, from first-order eigenvalue perturbation
     df_i/dtheta_g = (f_i/2) * f_{i,g}  with the modal strain-energy fraction f_{i,g} (mass-normalized modes);
  Sigma = diag[(tau_fold/100 * f_i)^2] — the REALIZED feature/discrepancy floor, not a measurement-noise floor.
Prior precision = 1/0.12^2 per log-multiplier. Reports eigenvalues/eigenvectors, how many parameter
COMBINATIONS clear prior precision, and raw-parameter mixing. Peak-to-mode matching is an approximation valid
for light damping (3%); the map is reported so falsely-informative features can be audited.

Also classifies each weak parameter via reduced finite perturbation (x1.2):
  in load path but below floor / genuinely out of load path / confounded (FIM off-diagonal mixing).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fem  # noqa: E402
from tmcmc import load_reduced, tau_for  # noqa: E402

WS = fem.WS
PRIOR_SD = 0.12
FLOORS = json.loads((WS / "out" / "features" / "discrepancy_floor.json").read_text())


def main() -> int:
    d = np.load(WS / "checkpoints" / "nominal_B0.npz")
    md = fem.modal_data_from_full({"freqs": d["freqs"], "phi": d["phi"]})
    feats = fem.model_features(md)
    red = load_reduced("B0")
    lam = (2 * np.pi * red["freqs0"]) ** 2
    frac = {g: np.diag(red["K_common"][g]) / np.maximum(lam, 1e-12) for g in fem.COMMON}

    folds = {f"fold_hold_{f}": [x for x in fem.FAMILIES if x != f] for f in fem.FAMILIES}
    out_folds = {}
    for fold, fams in folds.items():
        rows, sig, feat_map = [], [], []
        for p, (_r, _e, fam) in fem.TAP_PATHS.items():
            if fam not in fams:
                continue
            for fpk in feats[p]:
                i = int(np.argmin(np.abs(red["freqs0"] - fpk)))
                rows.append([0.5 * fpk * frac[g][i] for g in fem.COMMON])
                tau = tau_for(fold)
                sig.append((tau / 100.0 * fpk) ** 2)
                feat_map.append({"path": p, "feature_hz": round(float(fpk), 3),
                                 "matched_mode_hz": round(float(red["freqs0"][i]), 3)})
        J = np.array(rows)
        Sinv = np.diag(1.0 / np.array(sig))
        F = J.T @ Sinv @ J
        evals, evecs = np.linalg.eigh(F)
        prior_prec = 1.0 / PRIOR_SD ** 2
        n_above = int(np.sum(evals > prior_prec))
        combos = []
        for i in range(5, -1, -1):
            combos.append({
                "eigenvalue": float(evals[i]), "clears_prior_precision": bool(evals[i] > prior_prec),
                "mix": {g: round(float(evecs[j, i]), 4) for j, g in enumerate(fem.COMMON)},
            })
        out_folds[fold] = {"n_features": len(rows), "n_combinations_above_prior_precision": n_above,
                           "eigenvalues": [float(v) for v in evals[::-1]], "combinations": combos,
                           "prior_precision": prior_prec, "tau_percent": tau_for(fold),
                           "feature_mode_map": feat_map}

    # finite perturbation classification (x1.2 each group, reduced B0)
    classify = {}
    for gi, g in enumerate(fem.COMMON):
        th = np.zeros(6)
        th[gi] = np.log(1.2)
        rp = fem.reduced_solve(red, th)
        nn = min(rp["freqs"].size, red["freqs0"].size)
        dfrac = np.abs(rp["freqs"][:nn] - red["freqs0"][:nn]) / np.maximum(red["freqs0"][:nn], 1e-9)
        max_shift = float(np.max(dfrac))
        band = (red["freqs0"][:nn] >= fem.BAND[0]) & (red["freqs0"][:nn] <= fem.BAND[1])
        max_band_shift = float(np.max(dfrac[band])) if band.any() else 0.0
        tau_rel = FLOORS["inherited_global_floor_percent"] / 100.0
        if max_band_shift < 1e-6:
            cls = "genuinely_out_of_load_path"
        elif max_band_shift < tau_rel:
            cls = "in_load_path_below_discrepancy_floor"
        else:
            cls = "in_load_path_above_floor"
        classify[g] = {"max_rel_freq_shift_x1p2": max_shift, "max_in_band_rel_shift": max_band_shift,
                       "floor_rel": tau_rel, "classification": cls,
                       "max_strain_energy_fraction_in_band": float(np.max(
                           (frac[g] / np.maximum(sum(frac[h] for h in fem.COMMON)
                            + np.diag(red["K_fixed"]) / np.maximum(lam, 1e-12), 1e-12))[
                               (red["freqs0"] >= fem.BAND[0]) & (red["freqs0"] <= fem.BAND[1])]))}

    (WS / "out" / "identifiability" / "fim.json").write_text(json.dumps({
        "evaluated_at_realized_discrepancy_floor": True,
        "definition": "J^T Sigma^-1 J; J from first-order eigenvalue sensitivity of matched training features; "
                      "Sigma = (tau_fold/100 * f)^2 per feature; theta = log multipliers at theta=0",
        "eigenvalues": {f: v["eigenvalues"] for f, v in out_folds.items()},
        "n_combinations_above_prior_precision": {f: v["n_combinations_above_prior_precision"]
                                                 for f, v in out_folds.items()},
        "per_fold": out_folds,
        "finite_perturbation_classification": classify,
        "note": "broad/multimodal raw-parameter posteriors with stable transfer features are an "
                "under-identification finding, not a sampler bug",
    }, indent=2) + "\n")
    print(json.dumps({"n_above": {f: v["n_combinations_above_prior_precision"] for f, v in out_folds.items()},
                      "classes": {g: v["classification"] for g, v in classify.items()}}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
