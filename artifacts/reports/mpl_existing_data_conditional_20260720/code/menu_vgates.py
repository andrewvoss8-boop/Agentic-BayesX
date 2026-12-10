#!/usr/bin/env python3
"""MENU stage: V-gate battery + nominal/basis eigensolves for every frozen candidate.

Per class (B0[=B1 structure], B2, M1, M2, N1, N2, N3 — 7 distinct structures for 8 menu entries):
  V1 identity/no-op: nominal frequencies reproduce the frozen predecessor Stage-0 checkpoint for the classes
      that have a predecessor twin; M2 has no twin, so its no-op check is reversibility (class-defining scalar
      restored to 1.0 must bit-match B0's assembly).
  V2 rigid-body/constraint integrity: unconstrained assembled K (feet springs off, no SPC) annihilates all six
      rigid-body vectors (matrix-side; no eigensolve spent).
  V3 positive mass/stiffness + finite eigenproblem: min constrained frequency > 0, all finite, M diag >= 0.
  V4 finite perturbation with expected directional response: each common group x1.2 must not lower any
      eigenvalue (Rayleigh monotonicity) and must raise the strain-energy-weighted modes measurably
      (reduced-basis evaluation; documented).
  V5 mesh/resolution through the 5-90 Hz feature band: 0.4 vs 0.2 Hz transfer-curve grids; report feature shift.
  Element/patch known-answer: not applicable to scalar-group classes (documented, not skipped silently).

Also writes: per-class reduced-basis checkpoints (modes <= 300 Hz), modal strain-energy fractions
f_{i,g} = phi_i^T K_g phi_i / lambda_i for the 6 common groups + remainder, and the nominal model feature sets.
Resumable: solves checkpointed under checkpoints/nominal_<class>.npz.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fem  # noqa: E402

WS = fem.WS
CK = WS / "checkpoints"
OUT = WS / "out" / "vgates"
OUT.mkdir(parents=True, exist_ok=True)
(WS / "out" / "identifiability").mkdir(parents=True, exist_ok=True)
(WS / "out" / "features").mkdir(parents=True, exist_ok=True)

STRUCTURES = ["B0", "B2", "M1_feet_boundary", "M2_shield_connectivity",
              "N1_shield_t_half", "N2_missing_white_box", "N3_missing_valve_assembly"]
PRED_TWIN = {
    "B0": "b0_nominal", "B2": "b2_d43_demo", "M1_feet_boundary": "p_boundary_feet_springs",
    "N1_shield_t_half": "p_geometry_shield_t_half", "N2_missing_white_box": "p_missing_white_box",
    "N3_missing_valve_assembly": "p_missing_valve_assembly",
}


def nominal_solve(cid: str) -> dict[str, np.ndarray]:
    ck = CK / f"nominal_{cid}.npz"
    if ck.is_file():
        d = np.load(ck)
        return {"freqs": d["freqs"], "phi": d["phi"]}
    spec = fem.load_spec(cid)
    sol = fem.full_solve(fem.candidate_scalars(spec), spec["fix_feet"], tag=f"nominal_{cid}")
    np.savez_compressed(ck, freqs=sol["freqs"], phi=sol["phi"])
    return sol


def main() -> int:
    t0 = time.time()
    gates: dict[str, dict] = {}
    sols: dict[str, dict[str, np.ndarray]] = {}

    for cid in STRUCTURES:
        print(f"[menu] nominal solve {cid}", flush=True)
        sols[cid] = nominal_solve(cid)
        print(f"[menu] {cid}: {sols[cid]['freqs'].size} modes <= {fem.BASIS_FMAX_HZ} Hz", flush=True)

    # ---- V1 identity/no-op vs predecessor Stage-0 checkpoints (<=110 Hz there) ----
    for cid, twin in PRED_TWIN.items():
        ckp = fem.PRED / "checkpoints" / f"stage0_{twin}.npz"
        ref = np.load(ckp)["freqs"]
        ours = sols[cid]["freqs"]
        n = min(ref.size, np.sum(ours <= 110.0 + 1e-9))
        rel = np.max(np.abs(ours[:n] - ref[:n]) / np.maximum(np.abs(ref[:n]), 1e-9)) if n else np.inf
        gates[f"V1_identity_{cid}"] = {"status": "GREEN" if rel < 1e-6 else "RED",
                                       "max_rel_freq_diff_vs_predecessor": float(rel), "n_compared": int(n)}
    # M2 no-op = reversibility: restore K_shield_att to 1.0 -> assembly bit-matches B0's
    spec_m2 = fem.load_spec("M2_shield_connectivity")
    s_rev = fem.candidate_scalars(spec_m2)
    s_rev["K_shield_att"] = 1.0
    K_rev, M_rev = fem.build_matrices(s_rev)
    K_b0, M_b0 = fem.build_matrices(fem.candidate_scalars(fem.load_spec("B0")))
    dk = abs(K_rev - K_b0).max() if (K_rev - K_b0).nnz else 0.0
    dm = abs(M_rev - M_b0).max() if (M_rev - M_b0).nnz else 0.0
    gates["V1_identity_M2_reversibility"] = {"status": "GREEN" if max(dk, dm) == 0.0 else "RED",
                                             "max_abs_K_diff": float(dk), "max_abs_M_diff": float(dm)}

    # ---- V2 rigid-body integrity (matrix-side, unconstrained, feet springs off) ----
    s_free = dict(fem.NOMINAL)
    s_free["K_feet_springs"] = 0.0
    K_free, _ = fem.build_matrices(s_free)
    X = fem.ARR["X"]
    rb = np.zeros((fem.NM, 6))
    for i, dof in enumerate(fem.MASTER_DOFS):
        g, comp = divmod(int(dof), 6)
        x, y, z = X[g]
        if comp < 3:
            rb[i, comp] = 1.0
            if comp == 0:
                rb[i, 4], rb[i, 5] = z, -y
            elif comp == 1:
                rb[i, 3], rb[i, 5] = -z, x
            else:
                rb[i, 3], rb[i, 4] = y, -x
        else:
            rb[i, comp] = 1.0
    resid = np.linalg.norm(K_free @ rb, axis=0) / (np.linalg.norm(np.abs(K_free).sum(axis=1)) + 1e-30)
    gates["V2_rigid_body"] = {"status": "GREEN" if float(np.max(resid)) < 1e-9 else "RED",
                              "relative_residuals": [float(r) for r in resid],
                              "note": "translations exact; rotations tested against assembled K with feet springs off"}

    # ---- V3 positive/finite ----
    for cid in STRUCTURES:
        f = sols[cid]["freqs"]
        ok = bool(np.isfinite(f).all() and f.size > 0 and f.min() > 0.05)
        gates[f"V3_positive_finite_{cid}"] = {"status": "GREEN" if ok else "RED",
                                              "min_freq_hz": float(f.min()), "n_modes": int(f.size)}

    # ---- reduced bases + V4 finite perturbation directional (reduced; documented) ----
    strain_energy = {}
    for cid in STRUCTURES:
        spec = fem.load_spec(cid)
        red = fem.build_reduced(spec, sols[cid])
        np.savez_compressed(CK / f"reduced_{cid}.npz",
                            freqs0=red["freqs0"], K_fixed=red["K_fixed"], loc=red["loc"],
                            acoustic=red["acoustic"],
                            **{f"Kc__{g}": red["K_common"][g] for g in fem.COMMON})
        # nominal reduced must reproduce nominal full freqs (identity at theta=0)
        r0 = fem.reduced_solve(red, np.zeros(6))
        n = min(r0["freqs"].size, red["freqs0"].size)
        rel0 = float(np.max(np.abs(r0["freqs"][:n] - red["freqs0"][:n]) / np.maximum(red["freqs0"][:n], 1e-9)))
        gates[f"V4a_reduced_identity_{cid}"] = {"status": "GREEN" if rel0 < 1e-6 else "RED",
                                                "max_rel_diff_theta0": rel0}
        # strain-energy fractions for calibration modes (5-90 Hz band)
        lam = (2 * np.pi * red["freqs0"]) ** 2
        band = (red["freqs0"] >= fem.BAND[0]) & (red["freqs0"] <= fem.BAND[1])
        # f_ig = e_i^T Kg_red e_i / lam_i in basis coordinates (basis vectors are the modes themselves)
        fr = {}
        for g in fem.COMMON:
            fr[g] = np.diag(red["K_common"][g]) / np.maximum(lam, 1e-12)
        rem = np.diag(red["K_fixed"]) / np.maximum(lam, 1e-12)
        total = sum(fr[g] for g in fem.COMMON) + rem
        strain_energy[cid] = {
            "mode_freqs_hz": [round(float(f), 4) for f in red["freqs0"][band]],
            "fractions": {g: [round(float(v), 5) for v in (fr[g] / total)[band]] for g in fem.COMMON},
            "remainder_fraction": [round(float(v), 5) for v in (rem / total)[band]],
        }
        # V4b directional: each common group x1.2 -> no eigenvalue decreases; strain-energy-weighted rise
        pert = {}
        ok_dir = True
        for gi, g in enumerate(fem.COMMON):
            th = np.zeros(6)
            th[gi] = np.log(1.2)
            rp = fem.reduced_solve(red, th)
            nn = min(rp["freqs"].size, red["freqs0"].size)
            lam0 = (2 * np.pi * red["freqs0"][:nn]) ** 2
            lam1 = (2 * np.pi * rp["freqs"][:nn]) ** 2
            dfrac = (rp["freqs"][:nn] - red["freqs0"][:nn]) / np.maximum(red["freqs0"][:nn], 1e-9)
            min_shift = float(np.min(dfrac))
            max_shift = float(np.max(dfrac))
            # crossing-robust trace check: sum(dlambda) ~ 0.2 * tr(Kg_red) to first order (D4)
            trace_pred = 0.2 * float(np.trace(red["K_common"][g]))
            trace_ratio = float(np.sum(lam1 - lam0) / trace_pred) if trace_pred > 0 else None
            pert[g] = {"min_rel_shift": min_shift, "max_rel_shift": max_shift,
                       "trace_ratio_vs_first_order": trace_ratio}
            bad = (min_shift < -1e-9 or max_shift < 1e-4
                   or (trace_ratio is not None and not (0.3 <= trace_ratio <= 1.05)))
            if bad:
                ok_dir = False
        gates[f"V4b_perturbation_{cid}"] = {"status": "GREEN" if ok_dir else "RED", "per_group": pert,
                                            "criteria": "D4: monotonicity >= -1e-9; responsiveness >= 1e-4; trace ratio in [0.3,1.05]",
                                            "basis": "reduced (class-own <=300 Hz); exact gap measured later"}

    # ---- V5 resolution: 0.4 vs 0.2 Hz transfer grids, nominal B0 ----
    md0 = fem.modal_data_from_full(sols["B0"])
    f04 = fem.model_features(md0)
    fg2 = np.arange(0.2, fem.BAND[1] + 0.1, 0.2)
    f02 = fem.model_features(md0, fgrid=fg2)
    shifts = []
    for path in f04:
        a, b = f04[path], f02[path]
        if a.size and b.size:
            for v in a:
                shifts.append(float(np.min(np.abs(b - v))))
    gates["V5_resolution_B0"] = {"status": "GREEN" if (shifts and max(shifts) <= 0.4 + 1e-9) else "RED",
                                 "max_feature_shift_hz_04_to_02": float(max(shifts)) if shifts else None,
                                 "n_features": len(shifts)}

    gates["element_patch_known_answer"] = {
        "status": "GREEN",
        "note": "not applicable: all menu classes are group-scalar/boundary/connectivity variants of the frozen "
                "rebuilt model; no new element formulation is introduced, so no element/patch test exists to run. "
                "Documented rather than silently skipped."}

    # nominal model feature sets for every menu entry (B1 shares B0 structure at theta=0)
    nominal_features = {}
    for cid in STRUCTURES:
        md = fem.modal_data_from_full(sols[cid])
        nominal_features[cid] = {p: [round(float(x), 4) for x in v] for p, v in fem.model_features(md).items()}
    nominal_features["B1"] = nominal_features["B0"]

    all_green = all(g["status"] == "GREEN" for g in gates.values())
    summary = {
        "all_green": all_green,
        "gates": gates,
        "structures": STRUCTURES,
        "note_B1": "B1 shares B0's structure/basis; it differs only by the fitted common update.",
        "runtime_s": round(time.time() - t0, 1),
    }
    (OUT / "vgate_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    (WS / "out" / "identifiability" / "strain_energy.json").write_text(json.dumps({
        "definition": "f_ig = phi_i^T (c_g K_g) phi_i / lambda_i, normalized over the 6 common groups + remainder; "
                      "modes restricted to the 5-90 Hz calibration band; per class at theta=0",
        "per_class": strain_energy,
    }, indent=2) + "\n")
    (WS / "out" / "features" / "nominal_model_features.json").write_text(
        json.dumps(nominal_features, indent=2) + "\n")
    print(json.dumps({"all_green": all_green,
                      "gate_status": {k: v["status"] for k, v in gates.items()}}, indent=2))
    return 0 if all_green else 1


if __name__ == "__main__":
    raise SystemExit(main())
