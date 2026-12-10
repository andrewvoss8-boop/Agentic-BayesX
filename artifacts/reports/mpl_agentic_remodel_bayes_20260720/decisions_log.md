# Decisions log

## D0 — re-grounding

- Date/time: 2026-07-20 15:24 America/New_York
- Goal: determine whether a diagnosis-guided genuine-remodeling plus Bayesian-property-update pipeline
  improves locked, admissible held-out MPL observations over B0, B1, B2, and equal-budget random search.
- Last controlling decision: execute the attached 2026-07-20 campaign card autonomously and obey its
  Stage-0 stop rule before any science checker, model search, or posterior work.
- Next action: inventory and audit the 13 immutable raw records and frozen MPL FEM artifacts; then freeze the
  Stage-0 observable contract, precheck configuration, and fail-closed precheck before calculating a
  validity metric.
- Open ambiguity or `none`: none. The card defines the required precedence and stopping behavior.
- Decision and rationale: treat Stage 0 as the first scientific result. No model class may earn a score from
  a stronger observable label than the acquisition supports. The workspace was created with the provided
  bootstrap script; no science metric has been computed.
- Alternatives considered: beginning with D43 tuning or Bayesian fitting was rejected because either would
  spend model flexibility before proving that the existing response-only data discriminate model classes.

## D1 — unavailable successor study and local resource bounds

- Date/time: 2026-07-20 15:24 America/New_York
- Evidence: `artifacts/reports/shocksat_formulation_calibration_20260720/checker_report.json` currently reports
  overall RED and related runner processes are active. Only completion status was inspected; partial science
  results were not read.
- Decision: mark the formulation-calibration study unavailable for this dispatch and exclude it from every
  input, prior, operator, and conclusion, exactly as the campaign card directs.
- Resource decision: preserve serial full-order eigensolves and small checkpoints because the Mac has 16 GB
  memory and approximately 7.9 GiB free disk at dispatch. Disk exhaustion is a registered stop condition;
  this campaign will not delete or modify external artifacts to make room.
- Alternatives considered: waiting for the other study or reading its partial outputs would violate the
  dispatch rule and make this campaign depend on changing evidence.

## D2 — frozen Stage-0 observable and power-test design

- Date/time: 2026-07-20 15:41 America/New_York
- Decision: reject calibrated FRF and simultaneous transmissibility by acquisition; test acoustic
  repeated-source pseudo-transmissibility and location-specific response-only transfer features under the
  exact rules in `data_admissibility_contract.md` and `precheck_config.json`.
- Menu: B0 nominal, B2 at its documented D43 demonstration point, and four deliberately distinct validity
  perturbations (shield thickness geometry, compliant-foot boundary representation, white-box removal,
  valve-assembly removal). The perturbations test observable power; they are not later search proposals or
  assertions that confirmed hardware is absent.
- Threshold rationale: six-class balanced recovery >=0.70, Wilson lower bound above the Monte Carlo null
  95th percentile, B0-B2 contrast >=2 times empirical uncertainty, and at least 80% of all menu pairs above
  that same 2x threshold. These require useful separation while allowing one near-equivalent control pair.
- Acoustic nuisance: remove one scalar run gain by centering each log spectrum; require survival under a
  conservative 6 dB smooth frequency-dependent forcing-color perturbation. This explicitly carries the
  missing input rather than pretending it cancels.
- Empty proof: `precheck.py` exited 1 with overall RED before any registry, audit, or validity output existed;
  preserved at `logs/precheck_empty_report.json`.
- Lock: `PRECHECK.sha256` now fixes `precheck.py` and `precheck_config.json`; neither may be edited after this
  point. Changes would require a new campaign workspace, not an in-place threshold repair.

## D3 — checked YELLOW stop

- Date/time: 2026-07-20 15:49 America/New_York
- Result: acoustic recovery 0.814 (Wilson lower 0.798) and tap-feature recovery 0.947 (lower 0.937) both
  clear the chance-null 95th percentile 0.25, but the decision-relevant separation gates fail. Acoustic
  B0-B2 signal/uncertainty = 0.270 and pair fraction = 0.333. Tap B0-B2 = 1.521 and pair fraction = 0.600.
  Required values were 2.0 and 0.80.
- Decision: stop at Stage 0 with overall YELLOW. Do not write the science checker, freeze a likelihood/split,
  run B1/B2 Bayes, open A/R search, query DEV, or touch a vault. Good gross-class recovery does not override
  failure on B0 versus B2, the actual decision contrast.
- Minimum fallback: synchronized instrumented-hammer force, simultaneous fixed-reference responses, five
  accepted impacts/path, three independent re-mounts, and two force levels; exact request in `findings.md`.

## D4 — resumable execution and post-processing efficiency

- Six serial float64 eigensolves were checkpointed with BLAS pinned to one thread. The first detached-shell
  mechanisms available to the command runner did not persist, so the job was run nohup/disowned inside a
  persistent launcher shell; checkpoints survived an intentional post-processing restart.
- The initial acoustic null implementation repeated one expensive random feature calculation 60 times per
  batch. It was stopped before writing a verdict. The restart reused exact checkpoints and used the exact
  chance equivalence: classify one random feature sample per batch, then compare with 60 independent uniform
  labels, which remains Binomial(60,1/6). Thresholds, candidates, data, and metric definitions did not change.
- Runtime accounting carries the sampled first-process elapsed time as an explicit approximation rather than
  claiming unavailable sub-second command timing.

## D5 — human constraint: existing data only

- Date/time: 2026-07-20 America/New_York
- Human decision: "we have to make do with only this data, no more." New MPL acquisition is not available.
- Consequence: the minimum-test recommendation in D3 remains the technically preferred remedy but is not an
  actionable project path. The immutable Stage-0 YELLOW verdict is unchanged; it will not be relabeled GREEN,
  and its thresholds or precheck will not be edited after seeing the result.
- Successor framing: open a separate existing-data-only campaign whose decision is which model hypotheses
  remain plausible and how wide the condition-specific uncertainty must be—not which model has been validated.
  Use response-only tap transfer features as the primary conditional observable because they were closest to
  the frozen separation threshold (B0-B2 = 1.521 times uncertainty), with acoustic centered spectral shapes
  under 6 dB forcing-color uncertainty as a robustness arm.
- Claim ceiling: overall status is YELLOW at best. No posterior, ranking, or agent-versus-random result may be
  called externally validated, decisive, or predictive for unmeasured regimes. B0/B2 or class separation must
  remain inconclusive unless a new, independently frozen existing-data analysis clears its own uncertainty
  threshold without changing the acquisition facts.
- Evaluation: no true vault exists. Use nested leave-one-physical-response-family-out checks, block/hit
  resampling, explicit discrepancy floors, and model averaging when rankings are inside uncertainty.
- Alternatives considered: continuing the locked campaign as if Stage 0 were GREEN would violate its stop
  rule; declaring the project impossible would ignore the human requirement to extract the strongest bounded
  information available. A new scoped workspace preserves both the evidence and the constraint.
