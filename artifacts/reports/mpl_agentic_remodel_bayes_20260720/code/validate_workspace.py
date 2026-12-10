#!/usr/bin/env python3
"""Validate packaged Stage-0 objects against the frozen harness schemas."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path


WS = Path(__file__).resolve().parents[1]
REPO = WS.parents[2]
HARNESS = REPO / "docs" / "lab" / "mpl_agentic_remodel_bayes_harness"


def load_validator():
    spec = importlib.util.spec_from_file_location("mpl_harness_validator", HARNESS / "validate_harness.py")
    if spec is None or spec.loader is None:
        raise RuntimeError("could not load frozen harness validator")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.validate


def main() -> int:
    validate = load_validator()
    cases: list[tuple[str, Path, object]] = []

    candidate_schema = HARNESS / "schemas" / "candidate.schema.json"
    for path in sorted((WS / "out" / "candidates").glob("*.json")):
        cases.append((str(path.relative_to(WS)), candidate_schema, json.loads(path.read_text())))

    condition_schema = HARNESS / "schemas" / "condition.schema.json"
    for index, condition in enumerate(json.loads((WS / "condition_registry.json").read_text())):
        cases.append((f"condition_registry.json[{index}]", condition_schema, condition))

    cases.append(("RUN_STATE.json", HARNESS / "schemas" / "run_state.schema.json", json.loads((WS / "RUN_STATE.json").read_text())))

    results = []
    for artifact, schema_path, instance in cases:
        schema = json.loads(schema_path.read_text())
        errors = validate(instance, schema, artifact)
        results.append({"artifact": artifact, "schema": schema_path.name, "status": "GREEN" if not errors else "RED", "errors": errors})

    overall = "GREEN" if results and all(item["status"] == "GREEN" for item in results) else "RED"
    report = {"overall": overall, "validated_object_count": len(results), "results": results}
    (WS / "out" / "schema_validation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"overall": overall, "validated_object_count": len(results)}, indent=2))
    return 0 if overall == "GREEN" else 1


if __name__ == "__main__":
    raise SystemExit(main())
