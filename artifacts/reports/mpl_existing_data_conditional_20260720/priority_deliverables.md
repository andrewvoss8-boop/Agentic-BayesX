# Priority deliverables — MPL existing-data-only conditional ensemble

Controlling human decision (Andrew, 2026-07-20): "We have to make do with only this data, no more."
No new MPL measurement/sensor/channel/repeat/re-mount may be the actionable outcome. **Overall status has a
YELLOW ceiling by construction.** GREEN may describe only an internal conduct/integrity/numerical/schema/
convergence gate; overall is YELLOW unless a RED condition occurs. The predecessor Stage-0 YELLOW result
(`mpl_agentic_remodel_bayes_20260720`) is immutable evidence and is not edited, rerun, or relabeled.

| # | Priority ask (card) | Interpretation | Delivered in |
|---|---|---|---|
| 1 | Checked, condition-scoped plausibility ensemble over a small frozen physical model menu | Loss-tempered generalized-Bayes plausibility weights over B0/B1/B2 + genuine classes, computed only within the measured MPL conditions; never posterior probabilities of truth | `model_menu.json`, `candidates/`, `out/model_registry.json`, `out/verdicts.json`, `packet.md` |
| 2 | Property-update result carrying the empirical feature/discrepancy floor; never called externally validated | B1/B2/class updates scored with `tau_fold = max(0.7171801071%, fold_q95)` floor; language boundary enforced by checker | `inference_contract.md`, per-fold scores, `findings.md` |
| 3 | Leave-one-response-family-out predictive evidence using only registered records | Five outer folds holding out complete families; held-out equal-family feature loss with paired bootstrap uncertainty | `data_split_manifest.json`, per-fold/per-bootstrap score artifacts, figure 3 |
| 4 | Clear answer: which hypotheses remain plausible, which parameter combinations are informed, how wide uncertainty must remain | Conditional-preference rule OR plausibility set; modal strain-energy + FIM identifiability; sensitivity widths | `out/verdicts.json`, identifiability artifacts, `findings.md`, figures 6–7 |
| 5 | One-command hash-verified replay + human-review packet no stronger than the checker | `run_all.sh` reconstructs/hash-verifies every non-raw artifact; packet status copied from checker | `run_all.sh`, `packet.md`, `check.py`, `checker_report.json` |

## Acceptance
- Complete if it returns a broad/inconclusive ensemble; not required to choose a winner.
- RED (fatal): missing artifacts, changed frozen inputs, fabricated probabilities, hidden method swaps, claims
  above the YELLOW ceiling, leakage, unexplained data-removal narrowing, checker/hash violation, non-finite.
- Strongest permitted conclusion: "Using only the registered MPL response-only records, this model or ensemble
  is conditionally preferred for the analyzed response families under the stated feature, prior, damping, and
  discrepancy assumptions." If the conditional-preference rule does not clear: "The existing records support
  this plausibility set; they do not resolve a unique model beyond empirical and forcing uncertainty."
- Forbidden words for the result: "validated", "predictive in any condition", "calibrated FRF", "NUTS active",
  or any claim that a model weight is the probability the physical model is true.

## Execution status (this workspace is resumable; state machine in RUN_STATE.json)
INIT → FREEZE done and checker SHA-locked before first score. Heavy UPDATE/EXACT/ROBUSTNESS
(TMCMC over full-order eigensolves, ≥400-resample bootstrap, 5 folds × updatable classes × 3 seeds) run
detached and resumable. Every stage records inputs, hashes, command, start/end, status, checkpoint, next action.
