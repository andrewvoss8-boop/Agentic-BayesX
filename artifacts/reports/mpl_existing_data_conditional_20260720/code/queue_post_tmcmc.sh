#!/usr/bin/env bash
# Post-TMCMC pipeline: waits for the 126 TMCMC checkpoints, then runs the dependent stages sequentially.
set -uo pipefail
cd "$(dirname "$0")/.."
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
until [ "$(ls checkpoints/tmcmc/*.npz 2>/dev/null | wc -l)" -ge 126 ]; do sleep 30; done
echo "== tmcmc complete; diagnostics =="
python3 code/diagnostics.py       > logs/diagnostics.log 2>&1 || { echo DIAG_FAIL; exit 1; }
echo "== scores (exact confirmations; budget-ledgered) =="
python3 code/scores.py            > logs/scores.log 2>&1 || { echo SCORES_FAIL; exit 1; }
echo "== identifiability FIM =="
python3 code/identifiability_fim.py > logs/identifiability.log 2>&1 || { echo FIM_FAIL; exit 1; }
echo "== robustness + sensitivity =="
python3 code/robustness.py        > logs/robustness.log 2>&1 || { echo ROBUST_FAIL; exit 1; }
echo "== figures =="
python3 code/make_figures.py      > logs/figures.log 2>&1 || { echo FIGS_FAIL; exit 1; }
echo "QUEUE_DONE"
