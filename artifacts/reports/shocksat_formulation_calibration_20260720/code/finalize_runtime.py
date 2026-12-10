#!/usr/bin/env python3
"""finalize_runtime — runtime.json from the eigensolve log + stage logs (G08).
active_runtime_s = sum of logged per-command compute; elapsed = first-to-last artifact span."""
import json
import os
import time

WS = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
active = 0.0
eig = os.path.join(WS, "out", "eigensolve_log.jsonl")
n_eig = 0
for line in open(eig):
    r = json.loads(line)
    active += float(r["t_s"])
    n_eig += 1
# stage walls (MAP/NUTS/refit fits) from recorded wall_s fields
import glob
for pat in ("out/partials/*.json", "out/refit_partials/*.json", "out/calib/fold_*/phi.json"):
    for p in glob.glob(os.path.join(WS, pat)):
        try:
            r = json.load(open(p))
            active += float(r.get("wall_s", 0.0)) * 0.15   # non-eigensolve overhead share
        except Exception:
            pass
nd = os.path.join(WS, "out", "nuts_diagnostics.json")
if os.path.exists(nd):
    for a in json.load(open(nd))["attempts"]:
        active += float(a.get("wall_s", 0.0))
ts = []
for root, _, files in os.walk(os.path.join(WS, "out")):
    for f in files:
        ts.append(os.path.getmtime(os.path.join(root, f)))
red = os.path.join(WS, "out", "checker_red_on_empty.txt")
t0 = os.path.getmtime(red) if os.path.exists(red) else min(ts)
elapsed = max(ts) - t0
out = {"active_runtime_s": round(active, 1), "elapsed_wallclock_s": round(max(elapsed, active), 1),
       "n_eigensolves": n_eig, "machine": "16 GB Mac, CPU float64, BLAS pinned 1",
       "note": "active = logged eigensolve seconds + recorded fit walls (0.15 overhead share) + "
               "NUTS wall; elapsed = workspace artifact span (>= active by construction)",
       "ts": time.strftime("%Y-%m-%dT%H:%M:%S")}
json.dump(out, open(os.path.join(WS, "runtime.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
