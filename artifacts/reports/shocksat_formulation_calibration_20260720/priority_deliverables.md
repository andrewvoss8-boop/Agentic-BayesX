# priority_deliverables — FORMULATION CALIBRATION (2026-07-20)

| # | priority ask (card §) | interpretation | delivered where |
|---|---|---|---|
| P1 | F0 physical-plausibility verdict BEFORE calibration, three-way rule, evidence-based (§2) | mechanism from NASTRAN/shell-theory refs + real construction (drawings/deck now LOCAL in `references/shocksat_hardware/`) + ≥2 discriminating checks; verdict file timestamped before first calibration score | `out/f0_verdict.json`, `out/f0/` , packet §mechanism |
| P2 | Deliberate small-dim calibration, exact-basis scores only, LODO, no cross-fold reuse (§3) | ≤12 params (D0-D region rule), projected-forward search + exact-basis scoring split (D0 §4) | `out/calib/`, `out/partials/`, results table |
| P3 | Honest NUTS attempt + full convergence gate on ≥1 fold (§3) | NumPyro NUTS, 4 chains, float64, all-variable diagnostics; YELLOW+MAP fallback pre-registered | `out/nuts_diagnostics.json`, posterior figure |
| P4 | Controls: A1, mr2_elem5 as-is, random-prior n=6 (§3) | pinned + identity re-score + seeded draws (D0-E/F) | `out/results_table.json` |
| P5 | Pre-registration + immutable checker, RED on empty, conduct-invariant gates (§4) | this file set + `check.py` SHA-locked before science | `CHECKER.sha256`, `out/checker_red_on_empty.txt`, `checker_report.json` |
| P6 | Full packet: method-first packet.md, findings.md F0–F4 + DELIVERY RECOMMENDATION, verdicts.json, ≥5 figures, run_all.sh, runtime.json (§5) | as listed | workspace root, `figures/` |
| P7 | Continuity: notes/runs.md entry + project_log row, status copied from checker, science verdicts separate (§5) | Card-B D7 convention | `notes/runs.md`, `docs/report/project_log.md` |
| P8 | Vault rule as dispatched (§ vault) | NOT ticked ⇒ no +XY read ever; guard log proves 0 opens | `logs/vault_opens.jsonl` |

Ambiguities flagged and resolved in `decisions_log.md` D0 (A–J); none blocked dispatch (Andrew fixed
the four open dispatch choices 2026-07-20).
