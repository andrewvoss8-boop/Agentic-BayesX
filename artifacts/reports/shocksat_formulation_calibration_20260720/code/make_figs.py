#!/usr/bin/env python3
"""make_figs — run all figure scripts, tufte-lint them, and run the legibility QA.
Writes out/tufte_lint.json + out/legibility_qa.json (checker G10)."""
import json
import os
import subprocess
import sys
import time

WS = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
ROOT = os.path.abspath(os.path.join(WS, "..", "..", ".."))
LINT = os.path.join(ROOT, ".claude", "skills", "tufte-data-graphics", "scripts", "tufte_lint.py")
SCRIPTS = ["fig_mechanism.py", "fig_frf_overlay.py", "fig_posterior.py",
           "fig_results_table.py", "fig_control_check.py", "fig_identifiability.py"]

os.makedirs(os.path.join(WS, "figures"), exist_ok=True)
runs, lints = [], []
for s in SCRIPTS:
    p = os.path.join(WS, "code", s)
    r = subprocess.run([sys.executable, p], capture_output=True, text=True, timeout=900)
    runs.append({"script": s, "rc": r.returncode, "tail": (r.stdout + r.stderr)[-300:]})
    print(s, "rc", r.returncode)
    if r.returncode:
        print(r.stderr[-800:])
    lr = subprocess.run([sys.executable, LINT, p], capture_output=True, text=True)
    lints.append({"script": s, "rc": lr.returncode, "out": lr.stdout[-400:]})
ok_run = all(r["rc"] == 0 for r in runs)
json.dump({"pass": ok_run and all(l["rc"] == 0 for l in lints), "runs": runs, "lints": lints,
           "note": "lint is heuristic; deliberate deviations documented in packet.md",
           "ts": time.strftime("%Y-%m-%dT%H:%M:%S")},
          open(os.path.join(WS, "out", "tufte_lint.json"), "w"), indent=1)

# legibility QA: sizes, aspect, and non-empty pixel variance per figure
try:
    from PIL import Image
    import numpy as np
    qa = []
    for fn in sorted(os.listdir(os.path.join(WS, "figures"))):
        if not fn.endswith(".png"):
            continue
        im = Image.open(os.path.join(WS, "figures", fn))
        a = np.asarray(im.convert("L"), float)
        qa.append({"file": fn, "w": im.width, "h": im.height,
                   "min_dim_ok": bool(min(im.size) >= 600),
                   "nonblank": bool(a.std() > 5.0)})
    ok = len(qa) >= 5 and all(q["min_dim_ok"] and q["nonblank"] for q in qa)
    json.dump({"pass": bool(ok), "figures": qa,
               "criteria": "≥5 figures, min dimension ≥600 px at dpi 200 (readable fonts per "
                           "explicit fontsize settings), non-blank pixel variance",
               "ts": time.strftime("%Y-%m-%dT%H:%M:%S")},
              open(os.path.join(WS, "out", "legibility_qa.json"), "w"), indent=1)
    print("legibility:", ok, len(qa), "figures")
except ImportError:
    json.dump({"pass": False, "error": "PIL missing"},
              open(os.path.join(WS, "out", "legibility_qa.json"), "w"), indent=1)
