#!/bin/bash
# Queue A (detached, serial, resumable): baseline ref -> F0 control candidate + mr2 identity ->
# identity check -> A1 per-fold refits. BLAS pinned. Each stage resume-skips finished work.
set -e
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=python3
$PY code/run_stages.py baseline
$PY code/run_stages.py specs_a
# score both pending specs (f0ctrl_p203, mr2_elem5_ident); 'one' exits fast when none pending
for i in 1 2 3; do $PY code/run_stages.py one; done
$PY code/run_stages.py identity
$PY code/run_stages.py a1_refit
echo "QUEUE A DONE"
