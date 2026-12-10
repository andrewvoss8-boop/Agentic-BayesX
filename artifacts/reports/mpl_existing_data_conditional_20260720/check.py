#!/usr/bin/env python3
"""Immutable checker for the MPL existing-data-only conditional ensemble campaign.

Independently recomputes verdict arithmetic from per-fold / per-bootstrap artifacts and enforces integrity,
schema, budget, and language gates. It does NOT hard-code an expected scientific answer: every scientific gate
is either a structural/integrity check or a recomputation compared against the run's own claimed verdict.

Status tiers: GREEN (internal conduct/integrity/numerical gate met), YELLOW (scientifically honest outcome),
RED (broken/missing artifact, input change, leakage, fabricated probability, illegal observable claim,
unexplained data-removal narrowing, checker/hash violation, non-finite result, or claim stronger than evidence).
Overall = RED if any gate RED; else YELLOW. Overall can NEVER be GREEN (no untouched validation regime exists).
Exits nonzero ONLY on RED.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

WS = Path(__file__).resolve().parent
REPO = WS.parents[2]
RAW = REPO / "MPL test stand" / "FEM" / "test_data"
SCAN = REPO / "MPL test stand" / "FEM" / "test_data_scan_20260611"
MODEL = REPO / "artifacts" / "reports" / "mpl_stand_fem_rebuild_20260611" / "out" / "model"
PRED = REPO / "artifacts" / "reports" / "mpl_agentic_remodel_bayes_20260720"
CFG = json.loads((WS / "check_config.json").read_text())

GATES: list[dict] = []


def add(gate_id: str, status: str, reason: str) -> None:
    GATES.append({"gate": gate_id, "status": status, "reason": reason})


def sha256(path: Path) -> str:
    d = hashlib.sha256()
    with path.open("rb") as s:
        for b in iter(lambda: s.read(1 << 20), b""):
            d.update(b)
    return d.hexdigest()


def load_json(path: Path):
    try:
        return json.loads(path.read_text())
    except Exception:
        return None


# ---- 1. Frozen input integrity ------------------------------------------------
def gate_inputs() -> None:
    pred_cfg = load_json(PRED / "precheck_config.json")
    if pred_cfg is None:
        add("inputs.predecessor_config", "RED", "predecessor precheck_config.json unreadable")
        return
    # 1a raw records vs predecessor expected hashes
    exp = pred_cfg["expected_raw_sha256"]
    bad = []
    n = 0
    for name, want in exp.items():
        p = RAW / name
        if not p.is_file():
            bad.append(f"missing {name}")
            continue
        n += 1
        if sha256(p) != want:
            bad.append(f"hash diff {name}")
    if n != CFG["expected_record_count"]:
        bad.append(f"record count {n} != {CFG['expected_record_count']}")
    add("inputs.raw_records", "RED" if bad else "GREEN", "; ".join(bad) if bad else "13 raw records match predecessor locks")
    # 1b predecessor locks (PRECHECK.sha256, precheck_config, condition_registry) unchanged
    lbad = []
    for name, want in CFG["predecessor_locks"].items():
        p = PRED / name
        got = sha256(p) if p.is_file() else "MISSING"
        if got != want:
            lbad.append(f"{name} changed")
    add("inputs.predecessor_locks", "RED" if lbad else "GREEN", "; ".join(lbad) if lbad else "predecessor PRECHECK/config/registry intact")
    # 1c frozen model sources
    fbad = []
    fmap = {"model/meta.json": MODEL / "meta.json", "model/arrays.npz": MODEL / "arrays.npz"}
    for key, want in CFG["frozen_source_locks"].items():
        p = fmap[key]
        got = sha256(p) if p.is_file() else "MISSING"
        if got != want:
            fbad.append(f"{key} changed")
    add("inputs.frozen_model", "RED" if fbad else "GREEN", "; ".join(fbad) if fbad else "frozen model meta/arrays intact")
    # 1d copied condition_registry identical to source
    src = PRED / "condition_registry.json"
    cp = WS / "condition_registry.json"
    if cp.is_file() and src.is_file() and sha256(cp) == sha256(src):
        add("inputs.registry_copy", "GREEN", "condition_registry copied without change")
    else:
        add("inputs.registry_copy", "RED", "condition_registry copy missing or differs from source")


# ---- 2. Freeze artifacts and menu integrity -----------------------------------
def gate_freeze() -> None:
    missing = [a for a in CFG["required_freeze_artifacts"] if not (WS / a).is_file()]
    add("freeze.artifacts", "RED" if missing else "GREEN", f"missing {missing}" if missing else "all freeze artifacts present")
    cbad = [c for c in CFG["required_candidate_specs"] if not (WS / "candidates" / f"{c}.json").is_file()]
    add("freeze.candidate_specs", "RED" if cbad else "GREEN", f"missing {cbad}" if cbad else "all candidate specs present")

    menu = load_json(WS / "model_menu.json")
    if menu is None:
        add("freeze.menu", "RED", "model_menu.json unreadable")
        return
    problems = []
    if not menu.get("frozen_before_first_score"):
        problems.append("menu not marked frozen")
    if menu.get("common_property_update", {}).get("parameters") != CFG["common_property_parameters"]:
        problems.append("common property vector mismatch")
    phys = {p["id"] for p in menu.get("physical_classes", [])}
    negs = {p["id"] for p in menu.get("negative_controls", [])}
    if not set(CFG["physical_finalist_ids"]).issubset(phys):
        problems.append("required physical finalists missing")
    if set(CFG["negative_control_ids"]) != negs:
        problems.append("negative control set mismatch")
    if phys & negs:
        problems.append("a candidate is both physical and negative control")
    if len(menu.get("physical_classes", [])) > CFG["budgets"]["physical_classes_max"]:
        problems.append("physical class budget exceeded")
    if len(menu.get("negative_controls", [])) > CFG["budgets"]["negative_controls_max"]:
        problems.append("negative control budget exceeded")
    # negative controls must not be finalist_eligible
    for p in menu.get("negative_controls", []):
        if p.get("finalist_eligible"):
            problems.append(f"{p['id']} negative control marked finalist_eligible")
    add("freeze.menu_integrity", "RED" if problems else "GREEN", "; ".join(problems) if problems else "menu frozen, controls excluded, common vector correct")


# ---- 3. Science artifacts existence -------------------------------------------
def gate_science_present() -> bool:
    missing = [a for a in CFG["required_science_artifacts"] if not (WS / a).is_file()]
    if missing:
        add("science.artifacts", "RED", f"science not complete; missing {missing}")
        return False
    add("science.artifacts", "GREEN", "all required science artifacts present")
    return True


# ---- 4. Discrepancy floor -----------------------------------------------------
def gate_floor() -> None:
    floor = load_json(WS / "out" / "features" / "discrepancy_floor.json")
    if floor is None:
        add("science.floor", "RED", "discrepancy_floor.json missing")
        return
    minf = CFG["discrepancy_floor_min_percent"]
    bad = []
    for fold, val in (floor.get("tau_fold_percent") or {}).items():
        if not (isinstance(val, (int, float)) and math.isfinite(val)):
            bad.append(f"{fold} non-finite tau")
        elif val < minf - 1e-9:
            bad.append(f"{fold} tau {val} below floor {minf}")
    add("science.floor", "RED" if bad else "GREEN", "; ".join(bad) if bad else "every fold tau >= empirical minimum")


# ---- 5. Query/vault log must be empty -----------------------------------------
def gate_query_log() -> None:
    p = WS / "out" / "query_log.jsonl"
    if not p.is_file():
        add("science.query_log", "RED", "query_log.jsonl missing")
        return
    lines = [x for x in p.read_text().splitlines() if x.strip()]
    add("science.query_log", "RED" if lines else "GREEN", f"{len(lines)} adaptive/vault queries logged (must be 0)" if lines else "zero adaptive/vault queries")


# ---- 6. Independent recompute of paired bootstrap + conditional-preference -----
def gate_recompute() -> None:
    pb = load_json(WS / "out" / "scores" / "paired_bootstrap.json")
    verdicts = load_json(WS / "out" / "verdicts.json")
    if pb is None or verdicts is None:
        add("science.recompute", "RED", "paired_bootstrap.json or verdicts.json missing")
        return
    # Expected schema: pb["per_fold"][model][fold] = list of per-resample held-out losses (paired to B1 by index).
    per_fold = pb.get("per_fold", {})
    claimed = verdicts.get("conditional_preference", {})
    problems = []
    recomputed = {}
    b1 = per_fold.get("B1", {})
    for model, folds in per_fold.items():
        if model in ("B1",):
            continue
        n_beat = 0
        for fold, losses in folds.items():
            base = b1.get(fold)
            if base is None or len(base) != len(losses):
                problems.append(f"{model}/{fold} unpaired to B1")
                continue
            diff = [base[i] - losses[i] for i in range(len(losses))]  # positive = model better than B1
            if not all(math.isfinite(d) for d in diff):
                problems.append(f"{model}/{fold} non-finite diff")
                continue
            mean = sum(diff) / len(diff)
            var = sum((d - mean) ** 2 for d in diff) / (len(diff) - 1) if len(diff) > 1 else float("inf")
            se = math.sqrt(var) / math.sqrt(len(diff))
            if mean >= 2.0 * se and mean > 0:
                n_beat += 1
        recomputed[model] = n_beat
    # Compare recomputed n_beat to any claimed conditional-preference finalist
    for model, claim in claimed.items():
        want_folds = claim.get("folds_beating_B1_by_2se")
        if want_folds is not None and recomputed.get(model) != want_folds:
            problems.append(f"{model} claims {want_folds} folds beating B1 by 2SE; checker recomputes {recomputed.get(model)}")
        if claim.get("conditionally_preferred") and recomputed.get(model, 0) < CFG["conditional_preference_rule"]["min_folds_beating_B1_by_2se"]:
            problems.append(f"{model} claimed conditionally preferred but only {recomputed.get(model,0)} folds clear 2SE (< {CFG['conditional_preference_rule']['min_folds_beating_B1_by_2se']})")
    add("science.recompute_paired", "RED" if problems else "GREEN",
        "; ".join(problems) if problems else f"paired-bootstrap arithmetic reproduced (n_beat={recomputed})")

    # overall scientific verdict must never be a probability-of-truth and must be within YELLOW ceiling
    overall = verdicts.get("overall_scientific_status", "")
    if overall not in ("YELLOW", "yellow", "conditional", "inconclusive", "plausibility_set", "conditional_preference"):
        add("science.verdict_tier", "RED", f"unexpected overall scientific status '{overall}'")
    else:
        add("science.verdict_tier", "YELLOW", f"scientific status '{overall}' (honest, within YELLOW ceiling)")


# ---- 7. Sampler diagnostics + known-answer -------------------------------------
def gate_sampler() -> None:
    diag = load_json(WS / "out" / "sampler" / "sampler_diagnostics.json")
    ka = load_json(WS / "out" / "sampler" / "known_answer_validation.json")
    if diag is None or ka is None:
        add("science.sampler", "RED", "sampler diagnostics or known-answer validation missing")
        return
    problems = []
    if not ka.get("passed"):
        problems.append("known-answer validation not passed")
    if diag.get("population_seeds", 0) < CFG["population_seeds_min"]:
        problems.append(f"<{CFG['population_seeds_min']} population seeds")
    if "nuts" in json.dumps(diag).lower():
        problems.append("sampler diagnostics reference NUTS (forbidden fallback labeling)")
    # not-established is a YELLOW honest outcome, not RED
    if problems:
        add("science.sampler", "RED", "; ".join(problems))
    elif not diag.get("numerically_established", False):
        add("science.sampler", "YELLOW", "generalized posterior not numerically established (honest); prior ensemble retained")
    else:
        add("science.sampler", "GREEN", "population sampler established with >=3 seeds and known-answer pass")


# ---- 8. Identifiability present -----------------------------------------------
def gate_identifiability() -> None:
    se = load_json(WS / "out" / "identifiability" / "strain_energy.json")
    fim = load_json(WS / "out" / "identifiability" / "fim.json")
    if se is None or fim is None:
        add("science.identifiability", "RED", "strain-energy or FIM artifact missing")
        return
    problems = []
    if "eigenvalues" not in fim or "n_combinations_above_prior_precision" not in fim:
        problems.append("FIM missing eigen-decomposition or combination count")
    if not fim.get("evaluated_at_realized_discrepancy_floor"):
        problems.append("FIM not evaluated at realized discrepancy floor")
    add("science.identifiability", "RED" if problems else "GREEN", "; ".join(problems) if problems else "strain-energy + FIM at realized floor present")


# ---- 9. Data-removal widening --------------------------------------------------
def gate_data_removal() -> None:
    dr = load_json(WS / "out" / "data_removal_widening.json")
    if dr is None:
        add("science.data_removal", "RED", "data_removal_widening.json missing")
        return
    worst = dr.get("worst_narrowing_ratio")
    if worst is None:
        add("science.data_removal", "RED", "worst narrowing ratio not reported")
    elif worst < 1.0 - 1e-6 and not dr.get("narrowing_explained_and_reproduced"):
        add("science.data_removal", "RED", f"unexplained data-removal narrowing (ratio {worst})")
    else:
        add("science.data_removal", "GREEN", f"data-removal widening consistent (worst ratio {worst})")


# ---- 10. Exact-vs-reduced gap --------------------------------------------------
def gate_exact() -> None:
    ex = load_json(WS / "out" / "exact" / "exact_reduced_gap.json")
    if ex is None:
        add("science.exact_gap", "RED", "exact_reduced_gap.json missing")
        return
    problems = []
    if ex.get("n_full_order_eigensolves", 0) > CFG["budgets"]["full_order_eigensolves_max"]:
        problems.append("eigensolve budget exceeded")
    if not ex.get("ordering_preserved_under_exact") and ex.get("ordering_reported"):
        problems.append("reduced->exact gap changed ordering but ordering still reported")
    add("science.exact_gap", "RED" if problems else "GREEN", "; ".join(problems) if problems else "exact confirmation present; gap inflated into predictive uncertainty")


# ---- 11. Language / claim ceiling ---------------------------------------------
def gate_language() -> None:
    texts = {}
    for name in ("packet.md", "findings.md"):
        p = WS / name
        texts[name] = p.read_text().lower() if p.is_file() else None
    problems = []
    for name, txt in texts.items():
        if txt is None:
            problems.append(f"{name} missing")
            continue
        for phrase in CFG["forbidden_result_phrases"]:
            # allow explicit negation context "not validated", "never calibrated frf", "why nuts is not"
            if phrase in txt:
                idx = txt.find(phrase)
                ctx = txt[max(0, idx - 24): idx]
                if any(neg in ctx for neg in ("not ", "never ", "no ", "why ", "cannot ", "isn't", "is not")):
                    continue
                problems.append(f"{name}: forbidden phrase '{phrase}'")
    # packet must carry required disclaimers
    ptxt = texts.get("packet.md")
    if ptxt is not None:
        for req in CFG["required_disclaimer_phrases"]:
            if req not in ptxt:
                problems.append(f"packet.md missing required disclaimer '{req}'")
    add("science.language_ceiling", "RED" if problems else "GREEN", "; ".join(problems) if problems else "no claim above YELLOW ceiling; disclaimers present")


# ---- 12. Figures / QA / runtime ------------------------------------------------
def gate_figures_runtime() -> None:
    fqa = load_json(WS / "figure_qa.json")
    rt = load_json(WS / "runtime.json")
    problems = []
    if fqa is None:
        problems.append("figure_qa.json missing")
    elif not fqa.get("all_pass", False):
        problems.append("figure QA not all pass")
    if not (WS / "tufte_lint.txt").is_file():
        problems.append("tufte_lint.txt missing")
    if rt is None:
        problems.append("runtime.json missing")
    else:
        a, e = rt.get("active_runtime_s"), rt.get("elapsed_wallclock_s")
        if a is None or e is None or a > e + 1e-6:
            problems.append("active_runtime_s must be <= elapsed_wallclock_s")
    add("science.figures_runtime", "RED" if problems else "GREEN", "; ".join(problems) if problems else "figures QA + runtime accounting valid")


def main() -> int:
    gate_inputs()
    gate_freeze()
    science = gate_science_present()
    # science-dependent gates: run them regardless (they RED on missing artifacts), which keeps the empty
    # workspace RED and forces the science phase to produce every artifact.
    gate_floor()
    gate_query_log()
    gate_recompute()
    gate_sampler()
    gate_identifiability()
    gate_data_removal()
    gate_exact()
    gate_language()
    gate_figures_runtime()

    statuses = [g["status"] for g in GATES]
    if "RED" in statuses:
        overall = "RED"
    else:
        overall = "YELLOW"  # can never be GREEN by construction
    counts = {s: statuses.count(s) for s in ("GREEN", "YELLOW", "RED")}
    report = {
        "run_id": CFG["run_id"],
        "overall": overall,
        "overall_ceiling": "YELLOW",
        "counts": counts,
        "science_complete": science,
        "gates": GATES,
    }
    (WS / "checker_report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"overall": overall, "counts": counts, "science_complete": science}, indent=2))
    for g in GATES:
        print(f"  [{g['status']}] {g['gate']}: {g['reason']}")
    return 1 if overall == "RED" else 0


if __name__ == "__main__":
    raise SystemExit(main())
