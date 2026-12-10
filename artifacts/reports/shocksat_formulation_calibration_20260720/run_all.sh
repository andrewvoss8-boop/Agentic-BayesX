#!/bin/bash
# One-command replay — FORMULATION CALIBRATION card (2026-07-20). Fully resumable: every stage
# skip-loads finished artifacts (partials, splits, basis, calib folds, refits, figures inputs).
# Exits non-zero only on checker RED. ~40 serial k=200 eigensolves on first run (=> plan ~10-14 h
# detached on the 16 GB Mac; SERIAL ONLY — parallel eigensolves thrash to swap). BLAS pinned.
# ISOLATION: writes only inside this workspace (code/_common.py rebinds reused-module writes;
# study/pilot packages reached via symlinks; REUSED_code.sha256 hashes the read-only imports).
# VAULT: +XY never read (runtime guard logs/vault_opens.jsonl; option NOT ticked at dispatch).
set -e
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=python3

# ---- stage A: baseline + F0 control + identity + A1 refits (F0 evidence precedes calibration)
$PY code/run_stages.py baseline
$PY code/run_stages.py specs_a
for i in 1 2 3; do $PY code/run_stages.py one; done
$PY code/run_stages.py identity
$PY code/run_stages.py a1_refit

# ---- stage F0: V-gates V1/V2, residual-signature analysis. NOTE: the F0 VERDICT files
# (out/f0_verdict.json, out/f0/checks.json, out/f0_mechanism.md) are runner-authored evidence
# documents preserved verbatim; replay re-derives their numeric inputs but does not re-author them.
$PY code/cbuild.py
$PY code/f0_analysis.py
[ -f out/f0_verdict.json ] || { echo "F0 verdict missing"; exit 2; }

# ---- stage B: calibration (search on projected forward; scores exact-basis only)
$PY code/calibrate.py basis
$PY code/calibrate.py project
$PY code/calibrate.py v3
$PY code/calibrate.py map
$PY code/calibrate.py nuts
$PY code/run_stages2.py calib_score
$PY code/run_stages2.py calib_refit
$PY code/run_stages2.py rprior_specs
for i in 1 2 3 4 5 6 7; do $PY code/run_stages2.py one; done
$PY code/run_stages2.py rprior_refit
$PY code/run_stages2.py identgate
$PY code/run_stages2.py collect

# ---- figures + runtime + checker
$PY code/make_figs.py
$PY code/finalize_runtime.py
$PY check.py
