#!/usr/bin/env python3
"""INIT stage for the MPL existing-data-only conditional ensemble campaign.

Hashes every frozen raw record and every reused model/code artifact, verifies
them against the immutable predecessor locks, and writes provenance manifests.
It copies NO raw data into the workspace and MODIFIES NONE of the sources.

Exit nonzero (RED) if any frozen hash differs from its recorded expectation.
This stage does not fit a model, run a sampler, or score a candidate.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
REPO = WS.parents[2]
RAW = REPO / "MPL test stand" / "FEM" / "test_data"
SCAN = REPO / "MPL test stand" / "FEM" / "test_data_scan_20260611"
MODEL = REPO / "artifacts" / "reports" / "mpl_stand_fem_rebuild_20260611" / "out" / "model"
PRED = REPO / "artifacts" / "reports" / "mpl_agentic_remodel_bayes_20260720"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def parse_sha_file(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        digest, name = line.split(None, 1)
        out[name.strip()] = digest.strip()
    return out


def main() -> int:
    errors: list[str] = []
    pred_config = json.loads((PRED / "precheck_config.json").read_text())
    expected_raw = pred_config["expected_raw_sha256"]
    expected_frozen = pred_config["frozen_source_sha256"]

    # 1. Raw records: hash all 13, verify against predecessor expected_raw_sha256.
    raw_records = {}
    for name, want in sorted(expected_raw.items()):
        p = RAW / name
        if not p.is_file():
            errors.append(f"RAW MISSING: {name}")
            continue
        got = sha256(p)
        raw_records[name] = got
        if got != want:
            errors.append(f"RAW HASH DIFF: {name} got {got} want {want}")
    if len(raw_records) != 13:
        errors.append(f"expected 13 raw records, found {len(raw_records)}")

    # 2. Predecessor PRECHECK.sha256 unchanged (precheck.py + precheck_config.json).
    precheck_locks = parse_sha_file(PRED / "PRECHECK.sha256")
    precheck_now = {}
    for name, want in precheck_locks.items():
        p = PRED / name
        got = sha256(p) if p.is_file() else "MISSING"
        precheck_now[name] = got
        if got != want:
            errors.append(f"PRECHECK LOCK DIFF: {name} got {got} want {want}")

    # 3. Frozen model/scan sources verified against predecessor frozen_source_sha256.
    frozen_map = {
        "model/meta.json": MODEL / "meta.json",
        "model/arrays.npz": MODEL / "arrays.npz",
        "run_mapping.md": SCAN / "run_mapping.md",
        "features.json": SCAN / "features.json",
    }
    frozen_now = {}
    for key, path in frozen_map.items():
        got = sha256(path) if path.is_file() else "MISSING"
        frozen_now[key] = got
        want = expected_frozen.get(key)
        if want is not None and got != want:
            errors.append(f"FROZEN SOURCE DIFF: {key} got {got} want {want}")

    # 4. Reused model stiffness/mass group matrices (hash-recorded, not verified against a prior lock).
    group_hashes = {}
    groups_dir = MODEL / "groups"
    for p in sorted(groups_dir.glob("*.npz")):
        group_hashes[f"groups/{p.name}"] = sha256(p)
    for extra in ("T_rbe2.npz",):
        p = MODEL / extra
        if p.is_file():
            group_hashes[f"model/{extra}"] = sha256(p)

    # 5. Reused predecessor code (corrected/adapted downstream; recorded for traceability).
    reused_code = {}
    for p in sorted((PRED / "code").glob("*.py")):
        reused_code[f"predecessor/code/{p.name}"] = sha256(p)
    reused_code["predecessor/precheck.py"] = sha256(PRED / "precheck.py")
    reused_code["predecessor/precheck_config.json"] = sha256(PRED / "precheck_config.json")

    # 6. Copy condition_registry.json with recorded source hash, NO semantic change.
    src_reg = PRED / "condition_registry.json"
    reg_hash = sha256(src_reg)
    shutil.copyfile(src_reg, WS / "condition_registry.json")
    copied_hash = sha256(WS / "condition_registry.json")
    if copied_hash != reg_hash:
        errors.append("condition_registry copy hash mismatch")

    manifest = {
        "run_id": "mpl_existing_data_conditional_20260720",
        "controlling_decision": "existing data only; no new MPL acquisition; overall YELLOW ceiling by construction",
        "raw_records_sha256": raw_records,
        "raw_records_verified_against": "predecessor precheck_config.expected_raw_sha256",
        "predecessor_precheck_locks_now": precheck_now,
        "frozen_sources_now": frozen_now,
        "model_group_matrices_sha256": group_hashes,
        "reused_code_sha256": reused_code,
        "condition_registry_source": str(src_reg.relative_to(REPO)),
        "condition_registry_source_sha256": reg_hash,
        "copied_no_raw_data_into_workspace": True,
        "sources_modified": [],
        "integrity_ok": len(errors) == 0,
        "errors": errors,
    }
    (WS / "source_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")

    lines = ["# REUSED code and frozen model artifacts (sha256) — recorded at INIT\n"]
    for name, h in {**reused_code, **group_hashes, **frozen_now}.items():
        lines.append(f"{h}  {name}")
    (WS / "REUSED_code.sha256").write_text("\n".join(lines) + "\n")

    if errors:
        print("INIT RED: frozen-input integrity failure")
        for e in errors:
            print("  -", e)
        return 1
    print(f"INIT OK: 13 raw records verified, predecessor locks intact, "
          f"{len(group_hashes)} model matrices + {len(reused_code)} code artifacts hashed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
