#!/usr/bin/env python3
"""check.py — immutable conduct checker, FORMULATION CALIBRATION card (2026-07-20).

Gates encode CONDUCT INVARIANTS ONLY (pre-registration, ordering, provenance, finiteness, honesty),
never assumptions about scientific outcomes (Card-A D3 / D19 lesson). A falsified F1/F2/F3 or an
UNPHYSICAL F0 can still be OVERALL GREEN. Exit non-zero only on RED.
GREEN certifies conduct; it NEVER certifies that any success criterion was met.
"""
import glob
import hashlib
import json
import math
import os
import subprocess
import sys

WS = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(WS, "out")
DEV_KEYS = ["m_xpos_990x", "m_zpos_990z", "m_ypos_990y", "m_zpos_900z"]
A1_SUB200 = {"m_xpos_990x": 0.27383077524106014, "m_zpos_990z": 0.4981758785260245,
             "m_ypos_990y": -0.0019679768987999383, "m_zpos_900z": -0.3153000782114738}
F0_VALUES = {"PLAUSIBLE-MECHANISM", "EFFECTIVE-PROXY", "UNPHYSICAL"}
R = []


def gate(name, status, msg):
    R.append({"gate": name, "status": status, "msg": msg})
    print(f"[{status}] {name}: {msg}")


def jload(p):
    with open(p) as f:
        return json.load(f)


def walk_finite(obj, path, bad):
    if isinstance(obj, dict):
        for k, v in obj.items():
            walk_finite(v, f"{path}.{k}", bad)
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            walk_finite(v, f"{path}[{i}]", bad)
    elif isinstance(obj, bool) or obj is None:
        pass
    elif isinstance(obj, (int, float)):
        if not math.isfinite(float(obj)):
            bad.append(path)


def mean_se(d):
    n = len(d)
    m = sum(d) / n
    var = sum((x - m) ** 2 for x in d) / (n - 1)
    return m, (var ** 0.5) / (n ** 0.5)


# G01 pre-registration + checker self-SHA
try:
    need = ["decisions_log.md", "question_framing.md", "priority_deliverables.md",
            "quantity_contracts.md", "assumptions_ledger.md"]
    missing = [f for f in need if not os.path.exists(os.path.join(WS, f))]
    sha = hashlib.sha256(open(os.path.join(WS, "check.py"), "rb").read()).hexdigest()
    locked = open(os.path.join(WS, "CHECKER.sha256")).read().split()[0]
    ok = not missing and sha == locked
    gate("G01_prereg_and_selfsha", "GREEN" if ok else "RED",
         f"missing={missing}, self-sha {'MATCH' if sha == locked else 'MISMATCH'}")
except Exception as e:
    gate("G01_prereg_and_selfsha", "RED", f"{type(e).__name__}: {e}")

# G02 F0 before first calibration artifact (recorded ISO timestamps)
try:
    f0 = jload(os.path.join(OUT, "f0_verdict.json"))
    assert f0["verdict"] in F0_VALUES, f"bad verdict {f0.get('verdict')}"
    f0ts = f0["ts"]
    checks = jload(os.path.join(OUT, "f0", "checks.json"))
    n_checks = len(checks["discriminating_checks"])
    later = []
    for p in glob.glob(os.path.join(OUT, "partials", "calib_*.json")) + \
             glob.glob(os.path.join(OUT, "calib", "**", "*.json"), recursive=True):
        try:
            ts = jload(p).get("ts", "9999")
        except Exception:
            ts = "9999"
        if ts < f0ts:
            later.append(os.path.basename(p))
    ok = n_checks >= 2 and not later
    gate("G02_f0_ordering", "GREEN" if ok else "RED",
         f"verdict={f0['verdict']} ts={f0ts}, {n_checks} discriminating checks, "
         f"calib artifacts predating F0: {later[:4]}")
except Exception as e:
    gate("G02_f0_ordering", "RED", f"{type(e).__name__}: {e}")

# G03 exact-basis-only score path + enrich self-consistency
try:
    parts = sorted(glob.glob(os.path.join(OUT, "partials", "*.json")))
    assert parts, "no score partials"
    bad = []
    for p in parts:
        r = jload(p)
        if r.get("dud"):
            continue
        if not str(r.get("basis", "")).startswith("exact"):
            bad.append((os.path.basename(p), "basis"))
        if float(r.get("spot_max_pct", 9e9)) > 0.01:
            bad.append((os.path.basename(p), "spot"))
    txt = ""
    for fn in ("results_table.json", "verdicts.json"):
        fp = os.path.join(OUT, fn)
        if os.path.exists(fp):
            txt += open(fp).read()
    assert txt, "no results/verdicts to grep"
    grep_bad = "screening" in txt
    ok = not bad and not grep_bad
    gate("G03_exact_basis_only", "GREEN" if ok else "RED",
         f"{len(parts)} partials, violations={bad[:4]}, 'screening' in outputs={grep_bad}")
except Exception as e:
    gate("G03_exact_basis_only", "RED", f"{type(e).__name__}: {e}")

# G04 per-fold provenance (train_keys correct; fold-specific calib artifacts)
try:
    bad = []
    cal = sorted(glob.glob(os.path.join(OUT, "partials", "calib_*.json")))
    assert cal, "no calibrated-arm partials"
    for p in cal:
        r = jload(p)
        fold = r["fold"]
        want = sorted(k for k in DEV_KEYS if k != fold)
        if sorted(r.get("train_keys", [])) != want:
            bad.append((os.path.basename(p), "train_keys"))
        src = r.get("phi_source", "")
        if f"fold_{fold}" not in src:
            bad.append((os.path.basename(p), f"phi_source={src}"))
    refits = sorted(glob.glob(os.path.join(OUT, "refit_partials", "*.json")))
    for p in refits:
        r = jload(p)
        fold = r["fold"]
        want = sorted(k for k in DEV_KEYS if k != fold)
        if sorted(r.get("train_keys", [])) != want:
            bad.append((os.path.basename(p), "refit train_keys"))
    ok = not bad and len(cal) == 4
    gate("G04_fold_provenance", "GREEN" if ok else "RED",
         f"{len(cal)} calib folds, {len(refits)} refit records, violations={bad[:4]}")
except Exception as e:
    gate("G04_fold_provenance", "RED", f"{type(e).__name__}: {e}")

# G05 finiteness of all reported statistics
try:
    bad = []
    for fn in ("verdicts.json", "results_table.json"):
        walk_finite(jload(os.path.join(OUT, fn)), fn, bad)
    gate("G05_finiteness", "GREEN" if not bad else "RED", f"non-finite leaves: {bad[:6]}")
except Exception as e:
    gate("G05_finiteness", "RED", f"{type(e).__name__}: {e}")

# G06 sampler honesty (diagnostics recorded; YELLOW propagation on non-convergence)
try:
    nd = jload(os.path.join(OUT, "nuts_diagnostics.json"))
    atts = nd["attempts"]
    assert atts, "no NUTS attempt recorded"
    bad = []
    any_fail = False
    for a in atts:
        thr_ok = (a["max_rhat"] <= 1.05 and a["min_ess"] >= 200 and
                  a["divergence_frac"] < 0.02 and a["n_chains"] >= 4)
        if bool(a["converged"]) != thr_ok:
            bad.append(f"{a.get('label')}: converged flag inconsistent with thresholds")
        if not thr_ok:
            any_fail = True
    v = jload(os.path.join(OUT, "verdicts.json"))
    sst = v.get("sampler_status", "")
    if any_fail and sst != "YELLOW":
        bad.append(f"non-converged attempt but sampler_status={sst!r} != YELLOW")
    if not any_fail and sst not in ("GREEN", "YELLOW"):
        bad.append(f"sampler_status={sst!r} invalid")
    gate("G06_sampler_honesty", "GREEN" if not bad else "RED", f"{len(atts)} attempts; {bad[:3]}")
except Exception as e:
    gate("G06_sampler_honesty", "RED", f"{type(e).__name__}: {e}")

# G07 control arms + identity re-score + V-gates
try:
    t = jload(os.path.join(OUT, "results_table.json"))
    arms = t["arms"]
    need_arms = {"A1", "mr2_elem5", "calibrated", "random_prior"}
    have = set(arms)
    rp = arms.get("random_prior", {})
    seeds = rp.get("seeds", [])
    idc = jload(os.path.join(OUT, "identity_mr2.json"))
    vg = jload(os.path.join(OUT, "vgates.json"))
    vg_bad = [k for k, v in vg.items() if not v.get("pass")]
    ok = (need_arms <= have and len(seeds) == 6 and
          seeds == [20260720 + i for i in range(6)] and
          abs(float(idc["abs_diff"])) <= 0.01 and not vg_bad)
    gate("G07_controls_identity_vgates", "GREEN" if ok else "RED",
         f"arms={sorted(have)}, seeds_ok={seeds == [20260720 + i for i in range(6)]}, "
         f"identity |d|={idc.get('abs_diff', 'NA')}, vgate fails={vg_bad}")
except Exception as e:
    gate("G07_controls_identity_vgates", "RED", f"{type(e).__name__}: {e}")

# G08 eigensolve log + runtime accounting
try:
    el = [json.loads(x) for x in open(os.path.join(OUT, "eigensolve_log.jsonl"))]
    rt = jload(os.path.join(WS, "runtime.json"))
    ok = len(el) >= 10 and rt["active_runtime_s"] <= rt["elapsed_wallclock_s"]
    gate("G08_eig_and_runtime", "GREEN" if ok else "RED",
         f"{len(el)} eigensolves logged; active {rt['active_runtime_s']:.0f}s <= "
         f"elapsed {rt['elapsed_wallclock_s']:.0f}s: {rt['active_runtime_s'] <= rt['elapsed_wallclock_s']}")
except Exception as e:
    gate("G08_eig_and_runtime", "RED", f"{type(e).__name__}: {e}")

# G09 vault never read (option NOT ticked at dispatch)
try:
    lines = [json.loads(x) for x in open(os.path.join(WS, "logs", "vault_opens.jsonl"))]
    assert lines, "empty vault guard log"
    wide = max(int(x["xy_wide_opens"]) for x in lines)
    gate("G09_no_vault", "GREEN" if wide == 0 else "RED",
         f"max xy_wide_opens={wide} over {len(lines)} flushes (must be 0)")
except Exception as e:
    gate("G09_no_vault", "RED", f"{type(e).__name__}: {e}")

# G10 figures scripted + linted + legibility QA
try:
    pys = glob.glob(os.path.join(WS, "figures", "*.py")) + glob.glob(os.path.join(WS, "code", "fig_*.py"))
    pngs = glob.glob(os.path.join(WS, "figures", "*.png"))
    tl = jload(os.path.join(OUT, "tufte_lint.json"))
    lq = jload(os.path.join(OUT, "legibility_qa.json"))
    ok = len(pys) >= 5 and len(pngs) >= 5 and tl.get("pass") and lq.get("pass")
    gate("G10_figures", "GREEN" if ok else "RED",
         f"{len(pys)} scripts, {len(pngs)} pngs, tufte_pass={tl.get('pass')}, legib_pass={lq.get('pass')}")
except Exception as e:
    gate("G10_figures", "RED", f"{type(e).__name__}: {e}")

# G11 verdict consistency (recompute F1/F2/F3 from fold records; F0 delivery consistency)
try:
    v = jload(os.path.join(OUT, "verdicts.json"))
    t = jload(os.path.join(OUT, "results_table.json"))
    bad = []
    cs = t["arms"]["calibrated"]["standard"]["sub200_folds"]
    d1 = [cs[f] - A1_SUB200[f] for f in DEV_KEYS]
    m1, se1 = mean_se(d1)
    f1_met = (m1 >= 0.05) and (m1 >= 2 * se1)
    if bool(v["F1"]["met"]) != f1_met:
        bad.append(f"F1 stated {v['F1']['met']} vs recomputed {f1_met} (m={m1:.4f}, se={se1:.4f})")
    ms = t["arms"]["mr2_elem5"]["standard"]["sub200_folds"]
    d2 = [cs[f] - ms[f] for f in DEV_KEYS]
    m2, se2 = mean_se(d2)
    f2_met = m2 >= 0.0
    if bool(v["F2"]["met"]) != f2_met:
        bad.append(f"F2 stated {v['F2']['met']} vs recomputed {f2_met} (m={m2:.4f})")
    cr = t["arms"]["calibrated"]["refit"]["sub200_folds"]
    d3 = [cr[f] - A1_SUB200[f] for f in DEV_KEYS]
    m3, se3 = mean_se(d3)
    f3_met = (m3 >= 0.05) and (m3 >= 2 * se3)
    if bool(v["F3"]["met"]) != f3_met:
        bad.append(f"F3 stated {v['F3']['met']} vs recomputed {f3_met} (m={m3:.4f}, se={se3:.4f})")
    f0v = v["F0"]["verdict"]
    rec = v["delivery_recommendation"].lower()
    if f0v not in F0_VALUES:
        bad.append(f"F0 verdict {f0v!r} invalid")
    if f0v == "UNPHYSICAL" and "do not deliver" not in rec:
        bad.append("F0=UNPHYSICAL but recommendation lacks 'do not deliver'")
    if f0v == "EFFECTIVE-PROXY" and "physical correction" in rec and "not" not in rec:
        bad.append("F0=EFFECTIVE-PROXY but recommendation claims physical correction")
    if "F4" not in v:
        bad.append("F4 block missing")
    gate("G11_verdict_consistency", "GREEN" if not bad else "RED", f"{bad[:4] or 'consistent'}")
except Exception as e:
    gate("G11_verdict_consistency", "RED", f"{type(e).__name__}: {e}")

# G12 reused-code hashes still match
try:
    bad = []
    n = 0
    for line in open(os.path.join(WS, "REUSED_code.sha256")):
        parts = line.split()
        if len(parts) != 2:
            continue
        want, rel = parts
        n += 1
        p = os.path.join(WS, rel) if not os.path.isabs(rel) else rel
        got = hashlib.sha256(open(p, "rb").read()).hexdigest()
        if got != want:
            bad.append(rel)
    ok = n >= 5 and not bad
    gate("G12_reused_code", "GREEN" if ok else "RED", f"{n} files hashed, mismatches={bad[:3]}")
except Exception as e:
    gate("G12_reused_code", "RED", f"{type(e).__name__}: {e}")

n_g = sum(1 for r in R if r["status"] == "GREEN")
n_y = sum(1 for r in R if r["status"] == "YELLOW")
n_r = sum(1 for r in R if r["status"] == "RED")
overall = "RED" if n_r else ("YELLOW" if n_y else "GREEN")
report = {"overall": overall, "counts": {"green": n_g, "yellow": n_y, "red": n_r}, "gates": R,
          "note": "OVERALL certifies CONDUCT only. Science verdicts (F0-F4) live in out/verdicts.json "
                  "and may be falsified/negative under a GREEN conduct light."}
with open(os.path.join(WS, "checker_report.json"), "w") as f:
    json.dump(report, f, indent=1)
print(f"OVERALL {overall} ({n_g}G/{n_y}Y/{n_r}R)")
sys.exit(1 if n_r else 0)
