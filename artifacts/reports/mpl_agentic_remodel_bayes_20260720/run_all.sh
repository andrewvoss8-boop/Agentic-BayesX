#!/usr/bin/env bash
set -euo pipefail

workspace="$(cd "$(dirname "$0")" && pwd)"
repo="$(cd "$workspace/../../.." && pwd)"
cd "$workspace"

export OMP_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1

shasum -a 256 -c PRECHECK.sha256
python3 code/stage0.py
python3 precheck.py
python3 "$repo/.claude/skills/tufte-data-graphics/scripts/tufte_lint.py" code/make_figure.py > out/tufte_lint.txt
python3 code/make_figure.py
python3 code/package_stage0.py
python3 code/validate_workspace.py
python3 code/package_stage0.py
python3 precheck.py
python3 - <<'PY'
import json
from pathlib import Path

workspace = Path.cwd()
precheck = json.loads((workspace / "precheck_report.json").read_text())
figure_qa = json.loads((workspace / "out" / "figure_qa.json").read_text())
schema_qa = json.loads((workspace / "out" / "schema_validation.json").read_text())
assert precheck["overall"] == "YELLOW"
assert figure_qa["status"] == "GREEN"
assert figure_qa["manual_visual_review"].startswith("GREEN")
assert schema_qa["overall"] == "GREEN"
assert (workspace / "STAGE0_YELLOW_STOP").is_file()
print("REPLAY COMPLETE: checked Stage-0 YELLOW stop; figure QA GREEN")
PY
