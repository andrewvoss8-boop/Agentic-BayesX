#!/bin/bash
# Queue B (detached, serial, resumable): waits for queue A, then
# basis -> project -> V3 -> per-fold MAP -> NUTS (fold 1) -> exact calib scoring -> calib refits ->
# random-prior control (6 draws standard + best-draw refit) -> identifiability -> collect.
# Gated on out/f0_verdict.json existing (G02 ordering) - asserted below.
set -e
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=python3
[ -f out/f0_verdict.json ] || { echo "F0 verdict missing - refusing to calibrate"; exit 2; }
# wait for queue A (A1 refits) to finish
until grep -q "QUEUE A DONE" logs/queue_a.log 2>/dev/null; do sleep 120; done
$PY code/calibrate.py basis
$PY code/calibrate.py project
$PY code/calibrate.py v3
$PY code/calibrate.py map
[ -f out/calib/nuts_samples.npz ] || $PY code/calibrate.py nuts
$PY code/run_stages2.py calib_score
$PY code/run_stages2.py calib_refit
$PY code/run_stages2.py rprior_specs
for i in 1 2 3 4 5 6 7; do $PY code/run_stages2.py one; done
$PY code/run_stages2.py rprior_refit
$PY code/run_stages2.py identgate
$PY code/run_stages2.py collect
echo "QUEUE B DONE"
