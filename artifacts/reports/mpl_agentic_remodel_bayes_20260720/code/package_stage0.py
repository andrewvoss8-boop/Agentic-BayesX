#!/usr/bin/env python3
"""Package the checked Stage-0 YELLOW stop and replay manifests."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import numpy as np


WS = Path(__file__).resolve().parents[1]
REPO = WS.parents[2]
CONFIG = json.loads((WS / "precheck_config.json").read_text())
VALIDITY = json.loads((WS / "out" / "validity_gate.json").read_text())


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2) + "\n")


meta_hash = sha256(REPO / "artifacts" / "reports" / "mpl_stand_fem_rebuild_20260611" / "out" / "model" / "meta.json")
config_hash = sha256(WS / "precheck_config.json")
checkpoint_hashes = {candidate_id: sha256(WS / "checkpoints" / f"stage0_{candidate_id}.npz") for candidate_id in CONFIG["candidate_ids"]}

details = {
    "b0_nominal": dict(track="baseline", kind="property_only", family="none", hypothesis="Untouched photo/deck-derived MPL prior defines the weakly correlated reference class.", diagnostic="Frozen B0 required by the campaign card; no data diagnosis or update used.", operations=[]),
    "b2_d43_demo": dict(track="human", kind="combined", family="connectivity", hypothesis="Separate translational and rotational electronics-box mount compliance can create the observed rocking feature.", diagnostic="Human D43 control from the frozen predecessor, evaluated at its documented demonstration scalars.", operations=[dict(operator="split_mount_translation_rotation", targets=["electronics_box_mount"], values={"K_shield_att_scale": 0.3, "K_translation_scale": 0.3, "K_rotation_scale": 3.0}, units={"scales": "dimensionless"}, physical_bounds={"use": "validity demonstration point only"}, source="frozen predecessor D43")]),
    "p_geometry_shield_t_half": dict(track="baseline", kind="genuine_model_form", family="geometry", hypothesis="A deliberately thinner shield changes the low-band panel modal density enough to test observable power.", diagnostic="Validity stress perturbation only; not physically admissible for later search because 1.7 mm was confirmed.", operations=[dict(operator="change_shell_thickness", targets=["upper_shield", "lower_shield"], values={"thickness_scale": 0.5, "membrane_scale": 0.5, "bending_scale": 0.125, "mass_scale": 0.5}, units={"scales": "dimensionless"}, physical_bounds={"later_search": "excluded; confirmed thickness is 1.7 mm"}, source="deliberate Stage-0 power-test perturbation")]),
    "p_boundary_feet_springs": dict(track="baseline", kind="genuine_model_form", family="connectivity", hypothesis="Replacing fixed feet with finite six-DOF grounding springs tests sensitivity to boundary representation.", diagnostic="Frozen predecessor boundary-condition variant; validity stress perturbation only.", operations=[dict(operator="replace_spc_with_grounding_springs", targets=["four_stand_feet"], values={"K_feet_springs_scale": 1.0}, units={"scale": "dimensionless"}, physical_bounds={"nominal_spring": "1e8 lbf/in and in*lbf/rad"}, source="frozen predecessor feet_springs variant")]),
    "p_missing_white_box": dict(track="baseline", kind="genuine_model_form", family="missing_hardware", hypothesis="Removing the upper white-box mass and attachment tests whether the observable detects a known mounted item.", diagnostic="Deliberate omission for Stage-0 power only; photographs support the hardware, so this is not a later proposal.", operations=[dict(operator="remove_hardware_class", targets=["white_box_upper", "white_box_mount"], values={"mass_scale": 0.0, "attachment_scale": 0.0}, units={"scales": "dimensionless"}, physical_bounds={"later_search": "excluded; hardware observed"}, source="deliberate Stage-0 power-test perturbation")]),
    "p_missing_valve_assembly": dict(track="baseline", kind="genuine_model_form", family="missing_hardware", hypothesis="Removing the valve-frame model tests whether the observable detects a second known mounted subsystem.", diagnostic="Deliberate omission for Stage-0 power only; photographs support the hardware, so this is not a later proposal.", operations=[dict(operator="remove_hardware_class", targets=["valve_frame", "valve_mount", "valve_lumped_mass"], values={"stiffness_scales": 0.0, "mass_scales": 0.0}, units={"scales": "dimensionless"}, physical_bounds={"later_search": "excluded; hardware observed"}, source="deliberate Stage-0 power-test perturbation")]),
}

for candidate_id, item in details.items():
    spec = {
        "candidate_id": candidate_id,
        "track": item["track"],
        "round": 0,
        "candidate_kind": item["kind"],
        "operator_family": item["family"],
        "hypothesis": item["hypothesis"],
        "diagnostic_basis": item["diagnostic"],
        "operations": item["operations"],
        "continuous_parameters": [],
        "expected_signature": "A distinct set of location-specific transfer features or acoustic spectral shapes in the 5-90 Hz admission band.",
        "validation_artifacts": [f"checkpoints/stage0_{candidate_id}.npz", "out/validity_gate.json"],
        "source_hashes": {"model_meta": meta_hash, "precheck_config": config_hash, "checkpoint": checkpoint_hashes[candidate_id]},
        "budget": {"dev_queries": 0, "full_eigensolves": 1, "optimizer_starts": 0, "posterior_runs": 0},
    }
    write_json(WS / "out" / "candidates" / f"{candidate_id}.json", spec)

model_registry = []
for candidate_id in CONFIG["candidate_ids"]:
    with np.load(WS / "checkpoints" / f"stage0_{candidate_id}.npz", allow_pickle=False) as checkpoint:
        mode_count = int(checkpoint["freqs"].size)
    model_registry.append({
        "candidate_id": candidate_id,
        "stage": "validity_only",
        "candidate_spec": f"out/candidates/{candidate_id}.json",
        "checkpoint": f"checkpoints/stage0_{candidate_id}.npz",
        "checkpoint_sha256": checkpoint_hashes[candidate_id],
        "mode_count_through_110_hz": mode_count,
        "dev_score": None,
        "posterior": None,
    })
write_json(WS / "out" / "model_registry.json", model_registry)

operators = {
    "scope": "Stage-0 validity menu only; no operator was admitted to a science search",
    "operators": [
        {"operator": "split_mount_translation_rotation", "family": "connectivity", "candidate": "b2_d43_demo", "status": "reused_frozen_control"},
        {"operator": "change_shell_thickness", "family": "geometry", "candidate": "p_geometry_shield_t_half", "status": "validity_stress_only"},
        {"operator": "replace_spc_with_grounding_springs", "family": "connectivity", "candidate": "p_boundary_feet_springs", "status": "validity_stress_only"},
        {"operator": "remove_hardware_class:white_box", "family": "missing_hardware", "candidate": "p_missing_white_box", "status": "validity_stress_only"},
        {"operator": "remove_hardware_class:valve", "family": "missing_hardware", "candidate": "p_missing_valve_assembly", "status": "validity_stress_only"},
    ],
    "search_vgates": "NOT_EVALUATED_STAGE0_YELLOW_STOP",
}
write_json(WS / "out" / "operator_registry.json", operators)
(WS / "out" / "query_log.jsonl").write_text("")

verdicts = {
    "overall": "YELLOW",
    "stage0": "YELLOW",
    "selected_observable_class": None,
    "S1_remodeling_value": "NOT_EVALUATED_STAGE0_STOP",
    "S2_agent_intelligence": "NOT_EVALUATED_STAGE0_STOP",
    "S3_transfer": "NOT_EVALUATED_STAGE0_STOP",
    "S4_honesty": "NOT_EVALUATED_STAGE0_STOP",
    "class_level_remodeling": "NOT_EVALUATED_STAGE0_STOP",
    "sampler": "NOT_RUN",
    "dev_queries": 0,
    "vault_queries": 0,
    "reason": VALIDITY["selection"]["reason"],
    "worst_case": {
        "acoustic_b0_b2_signal_to_uncertainty": VALIDITY["observable_results"]["repeated_source_pseudo_transmissibility"]["b0_b2_signal_to_uncertainty"],
        "acoustic_pair_fraction": VALIDITY["observable_results"]["repeated_source_pseudo_transmissibility"]["pair_fraction_above_threshold"],
        "tap_b0_b2_signal_to_uncertainty": VALIDITY["observable_results"]["response_only_features"]["b0_b2_signal_to_uncertainty"],
        "tap_pair_fraction": VALIDITY["observable_results"]["response_only_features"]["pair_fraction_above_threshold"],
    },
}
write_json(WS / "out" / "verdicts.json", verdicts)

precheck_report = json.loads((WS / "precheck_report.json").read_text())
precheck_report["checker_scope"] = "Stage-0 immutable precheck; full science checker intentionally not created after YELLOW stop"
write_json(WS / "checker_report.json", precheck_report)

created = json.loads((WS / "BOOTSTRAP_MANIFEST.json").read_text())["created_at"]
created_dt = datetime.fromisoformat(created)
now = datetime.now(timezone.utc)
elapsed = (now - created_dt).total_seconds()
stage0_log = (WS / "logs" / "stage0.log").read_text()
completed_stage0_runtimes = [float(value) for value in re.findall(r'"runtime_s":\s*([0-9.]+)', stage0_log)]
runtime_components = {
    "first_serial_audit_six_eigensolves_and_aborted_unwritten_postprocess_s": 407.0,
    "completed_stage0_and_replay_runs_s": sum(completed_stage0_runtimes),
    "precheck_plot_lint_package_approx_s": 4.0,
}
runtime = {
    "active_runtime_s": sum(runtime_components.values()),
    "elapsed_wallclock_s": elapsed,
    "active_runtime_components": runtime_components,
    "completed_stage0_runtime_samples_s": completed_stage0_runtimes,
    "accounting_note": "The active total is the exact sum of the displayed components. The first component is the last sampled process elapsed time before the postprocess-only restart; completed Stage-0 run times are parsed from logs/stage0.log. Small orchestration commands are explicitly approximate because the command runner did not preserve their individual timings.",
    "machine": "Mac CPU, 16 GB memory",
    "blas_threads": 1,
    "float_precision": "float64",
}
assert runtime["active_runtime_s"] <= runtime["elapsed_wallclock_s"]
write_json(WS / "runtime.json", runtime)

state = json.loads((WS / "RUN_STATE.json").read_text())
state["current_stage"] = "COMPLETE"
state["status"] = "complete"
state["updated_at"] = now.isoformat()
completed = {"INIT", "DATA_AUDIT", "VALIDITY", "REPORT", "COMPLETE"}
for stage in state["stages"]:
    if stage["name"] in completed:
        stage["status"] = "complete"
        stage["attempts"] = max(1, stage["attempts"])
        stage["command"] = {
            "INIT": "bootstrap.py",
            "DATA_AUDIT": "python3 code/stage0.py",
            "VALIDITY": "python3 code/stage0.py && python3 precheck.py",
            "REPORT": "python3 code/make_figure.py && python3 code/package_stage0.py",
            "COMPLETE": "bash run_all.sh",
        }[stage["name"]]
        stage["started_at"] = stage["started_at"] or created
        stage["completed_at"] = now.isoformat()
    else:
        stage["command"] = "NOT RUN: pre-registered Stage-0 YELLOW stop"
        stage["blocker"] = "No observable class cleared the discriminating-validity gate"
        stage["fallback"] = "Acquire the minimum synchronized force/multi-response test in findings.md, then re-dispatch in a new workspace"
state["stages"][1]["output_hashes"] = {"condition_registry.json": sha256(WS / "condition_registry.json"), "out/data_audit.json": sha256(WS / "out" / "data_audit.json")}
state["stages"][2]["output_hashes"] = {"out/validity_gate.json": sha256(WS / "out" / "validity_gate.json"), "precheck_report.json": sha256(WS / "precheck_report.json")}
write_json(WS / "RUN_STATE.json", state)

source_files = [
    REPO / "artifacts" / "reports" / "mpl_stand_fem_rebuild_20260611" / "out" / "model" / "meta.json",
    REPO / "artifacts" / "reports" / "mpl_stand_fem_rebuild_20260611" / "out" / "model" / "arrays.npz",
    REPO / "MPL test stand" / "FEM" / "test_data_scan_20260611" / "run_mapping.md",
    REPO / "MPL test stand" / "FEM" / "test_data_scan_20260611" / "features.json",
]
source_files.extend(sorted((REPO / "artifacts" / "reports" / "mpl_stand_fem_rebuild_20260611" / "out" / "model" / "groups").glob("*.npz")))
(WS / "REUSED_code.sha256").write_text("".join(f"{sha256(path)}  {path.relative_to(REPO)}\n" for path in source_files))

(WS / "STAGE0_YELLOW_STOP").write_text("Checked YELLOW stop: no admissible discriminating observable; FREEZE through VAULT were not run.\n")

manifest_files = []
for path in sorted(WS.rglob("*")):
    if not path.is_file() or path.name == "manifest.json" or "__pycache__" in path.parts or path.name == ".DS_Store":
        continue
    manifest_files.append({"path": str(path.relative_to(WS)), "sha256": sha256(path), "bytes": path.stat().st_size})
write_json(WS / "manifest.json", {"run_id": CONFIG["run_id"], "overall": "YELLOW", "stage0_only": True, "files": manifest_files})
print(json.dumps({"overall": "YELLOW", "candidate_specs": len(details), "manifest_files": len(manifest_files), "elapsed_wallclock_s": elapsed}, indent=2))
