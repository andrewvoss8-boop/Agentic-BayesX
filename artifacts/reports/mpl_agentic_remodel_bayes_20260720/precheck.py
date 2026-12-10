#!/usr/bin/env python3
"""Immutable Stage-0 checker for the MPL observable-admissibility campaign."""

from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any


WS = Path(__file__).resolve().parent
REPO = WS.parents[2]
RAW = REPO / "MPL test stand" / "FEM" / "test_data"
CONFIG = json.loads((WS / "precheck_config.json").read_text())


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def finite_tree(value: Any) -> bool:
    if isinstance(value, bool) or value is None or isinstance(value, str):
        return True
    if isinstance(value, (int, float)):
        return math.isfinite(float(value))
    if isinstance(value, list):
        return all(finite_tree(item) for item in value)
    if isinstance(value, dict):
        return all(finite_tree(item) for item in value.values())
    return False


def gate(status: str, detail: str, **evidence: Any) -> dict[str, Any]:
    return {"status": status.upper(), "detail": detail, **evidence}


def verify_lock() -> tuple[bool, dict[str, Any]]:
    lock = WS / "PRECHECK.sha256"
    if not lock.is_file():
        return False, {"reason": "PRECHECK.sha256 absent (expected on empty proof)"}
    expected: dict[str, str] = {}
    for line in lock.read_text().splitlines():
        fields = line.split()
        if len(fields) >= 2:
            expected[Path(fields[-1]).name] = fields[0]
    required = {"precheck.py", "precheck_config.json"}
    if set(expected) != required:
        return False, {"reason": "lock must contain exactly precheck.py and precheck_config.json", "entries": sorted(expected)}
    actual = {name: sha256(WS / name) for name in sorted(required)}
    return actual == expected, {"expected": expected, "actual": actual}


def verify_raw() -> tuple[bool, dict[str, Any]]:
    expected = CONFIG["expected_raw_sha256"]
    actual: dict[str, str | None] = {}
    for name in sorted(expected):
        path = RAW / name
        actual[name] = sha256(path) if path.is_file() else None
    present = sorted(path.name for path in RAW.glob("*.csv"))
    ok = actual == expected and present == sorted(expected)
    return ok, {"expected_count": len(expected), "present_count": len(present), "actual_sha256": actual}


def validate_registry(registry: Any) -> tuple[bool, dict[str, Any]]:
    if not isinstance(registry, list):
        return False, {"reason": "registry is not a list"}
    required = {
        "condition_id", "raw_files", "configuration", "response", "excitation",
        "acquisition", "input_relation", "data_quality",
        "admissible_observable_class", "split_eligibility",
    }
    ids: list[str] = []
    files: list[str] = []
    errors: list[str] = []
    for index, row in enumerate(registry):
        if not isinstance(row, dict) or set(row) != required:
            errors.append(f"row {index}: wrong top-level keys")
            continue
        ids.append(str(row["condition_id"]))
        files.extend(row["raw_files"])
        if row["excitation"].get("input_measured") is not False:
            errors.append(f"row {index}: input_measured must be false")
        relation = row["input_relation"]
        if relation.get("shared_realization") or relation.get("shared_clock"):
            errors.append(f"row {index}: single-channel sequential relation overstated")
        acquisition = row["acquisition"]
        if abs(float(acquisition.get("sample_rate_hz", 0.0)) - 10000.0) > 1e-9:
            errors.append(f"row {index}: sample rate not 10 kHz")
        if row["admissible_observable_class"] in {"calibrated_frf", "simultaneous_transmissibility"}:
            errors.append(f"row {index}: illegal observable class")
    expected_files = sorted(CONFIG["expected_raw_sha256"])
    ok = (
        not errors
        and len(registry) == len(expected_files)
        and len(ids) == len(set(ids))
        and sorted(files) == expected_files
    )
    return ok, {"rows": len(registry), "unique_ids": len(set(ids)), "files": sorted(files), "errors": errors}


def class_green(result: dict[str, Any]) -> tuple[bool, list[str]]:
    a = CONFIG["admission"]
    failures: list[str] = []
    if not result.get("legal", False):
        failures.append("acquisition relation illegal")
    if int(result.get("n_condition_families", 0)) < int(a["minimum_condition_families"]):
        failures.append("too few condition families")
    if not result.get("finite", False):
        failures.append("non-finite statistic")
    if float(result.get("balanced_recovery", -math.inf)) < float(a["minimum_balanced_recovery"]):
        failures.append("balanced recovery below threshold")
    if float(result.get("recovery_wilson_lower", -math.inf)) <= float(result.get("null_recovery_q95", math.inf)):
        failures.append("recovery lower bound does not clear null q95")
    threshold = float(a["minimum_signal_to_uncertainty"])
    if float(result.get("b0_b2_signal_to_uncertainty", -math.inf)) < threshold:
        failures.append("B0-B2 contrast below uncertainty threshold")
    if float(result.get("pair_fraction_above_threshold", -math.inf)) < float(a["minimum_pair_fraction_above_threshold"]):
        failures.append("too few pairwise contrasts clear uncertainty")
    if not result.get("conservative_arm", False):
        failures.append("conservative uncertainty arm failed")
    return not failures, failures


def recompute_science(validity: dict[str, Any]) -> tuple[str, str | None, dict[str, Any]]:
    results = validity.get("observable_results", {})
    order = [
        "calibrated_frf",
        "simultaneous_transmissibility",
        "repeated_source_pseudo_transmissibility",
        "response_only_features",
    ]
    checks: dict[str, Any] = {}
    selected: str | None = None
    for name in order:
        result = results.get(name, {})
        if name in {"calibrated_frf", "simultaneous_transmissibility"}:
            ok = False
            failures = ["acquisition relation illegal"]
        else:
            ok, failures = class_green(result)
        checks[name] = {"green": ok, "failures": failures}
        if selected is None and ok:
            selected = name
    return ("GREEN" if selected else "YELLOW"), selected, checks


def main() -> int:
    gates: dict[str, Any] = {}
    lock_ok, lock_ev = verify_lock()
    gates["P00_precheck_integrity"] = gate("GREEN" if lock_ok else "RED", "immutable precheck/config hash", **lock_ev)

    raw_ok, raw_ev = verify_raw()
    gates["P01_raw_integrity"] = gate("GREEN" if raw_ok else "RED", "13 raw CSV hashes and exact file set", **raw_ev)

    registry_path = WS / "condition_registry.json"
    registry = json.loads(registry_path.read_text()) if registry_path.is_file() else None
    reg_ok, reg_ev = validate_registry(registry)
    gates["P02_condition_registry"] = gate("GREEN" if reg_ok else "RED", "one legal acquisition row per raw record", **reg_ev)

    audit_path = WS / "out" / "data_audit.json"
    audit = json.loads(audit_path.read_text()) if audit_path.is_file() else None
    audit_ok = isinstance(audit, dict) and audit.get("raw_file_count") == 13 and audit.get("input_measured_count") == 0 and audit.get("max_channels_per_file") == 2
    gates["P03_data_audit"] = gate("GREEN" if audit_ok else "RED", "raw header/count/sample-grid audit", evidence=audit)

    validity_path = WS / "out" / "validity_gate.json"
    validity = json.loads(validity_path.read_text()) if validity_path.is_file() else None
    candidate_ok = isinstance(validity, dict) and validity.get("candidate_ids") == CONFIG["candidate_ids"]
    finite_ok = candidate_ok and finite_tree(validity)
    gates["P04_validity_artifact"] = gate("GREEN" if candidate_ok else "RED", "frozen six-candidate menu present", expected=CONFIG["candidate_ids"], observed=None if not isinstance(validity, dict) else validity.get("candidate_ids"))
    gates["P05_finite_statistics"] = gate("GREEN" if finite_ok else "RED", "all Stage-0 statistics finite")

    conduct_red = any(item["status"] == "RED" for item in gates.values())
    if conduct_red:
        science_status, selected, science_checks = "NOT_EVALUATED", None, {}
        overall = "RED"
    else:
        science_status, selected, science_checks = recompute_science(validity)
        saved = validity.get("selection", {})
        selection_consistent = saved.get("selected_observable_class") == selected and saved.get("status") == science_status
        gates["P06_independent_verdict"] = gate("GREEN" if selection_consistent else "RED", "saved selection matches independent arithmetic", saved=saved, recomputed={"status": science_status, "selected_observable_class": selected}, class_checks=science_checks)
        overall = "RED" if not selection_consistent else science_status

    report = {
        "run_id": CONFIG["run_id"],
        "overall": overall,
        "stage0_science_status": science_status,
        "selected_observable_class": selected,
        "gates": gates,
        "note": "Exit is non-zero only on RED. A checked YELLOW is the pre-registered honest Stage-0 stop.",
    }
    (WS / "precheck_report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    return 1 if overall == "RED" else 0


if __name__ == "__main__":
    raise SystemExit(main())
