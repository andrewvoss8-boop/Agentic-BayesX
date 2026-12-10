#!/usr/bin/env bash
# One-command replay for the MPL existing-data-only conditional ensemble campaign.
# Reconstructs or hash-verifies every non-raw artifact. Content-addressed checkpoints (nominal/reduced/tmcmc/
# exact npz) are REUSED when present — the packet distinguishes full recomputation from replay. Deleting
# checkpoints/ forces full recomputation (hours). Exits nonzero ONLY on checker RED.
set -euo pipefail
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1

echo "== INIT: hash + verify all frozen inputs against predecessor locks =="
python3 code/init_freeze.py

echo "== FREEZE: regenerate frozen candidate specs (reproducible; menu frozen) =="
python3 code/make_candidate_specs.py

echo "== verify checker is unmodified (SHA-locked) =="
shasum -a 256 -c CHECKER.sha256

echo "== FEATURES: observed tap features + empirical discrepancy floors =="
python3 code/features.py

echo "== MENU: V-gates + nominal/basis solves (reuses checkpoints) =="
python3 code/menu_vgates.py

echo "== UPDATE: known-answer + TMCMC sweep (reuses checkpoints; ~1 h if recomputing) =="
python3 code/tmcmc.py

echo "== diagnostics =="
python3 code/diagnostics.py

echo "== EXACT + scoring (budget-ledgered full-order confirmations) =="
python3 code/scores.py

echo "== identifiability (strain energy written by MENU; FIM here) =="
python3 code/identifiability_fim.py

echo "== ROBUSTNESS: acoustic 1.5/3/6 dB + sensitivity axes =="
python3 code/robustness.py

echo "== figures (Tufte checklist; see tufte_lint.txt) =="
python3 code/make_figures.py

echo "== finalize: verdicts/registry/runtime/manifest/figure QA =="
python3 code/finalize.py

echo "== CHECKER (immutable; exits nonzero only on RED) =="
python3 check.py
