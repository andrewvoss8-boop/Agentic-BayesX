# question_framing — pre-registered questions and success rules (verbatim from the card, F0–F4)

Card: "DELIBERATE FORMULATION/GEOMETRY CALIBRATION of the ShockSat twin" (issued 2026-07-20, lead
Claude/Fable, dispatched by Andrew). Vault choice AS DISPATCHED: **NOT ticked — the +XY vault is NOT
read; no vault leg exists in this study.**

## The questions (verbatim)
- **F0 (physical-plausibility gate, decides delivery):** is there a defensible physical mechanism, or
  is the formulation knob an effective-stiffness fudge that happens to fit?
- **F1:** does a DELIBERATELY calibrated formulation/geometry model beat A1 on exact-basis held-out
  sub-200 by **≥ +0.05 AND ≥ 2×paired-fold-SE** (the S1-class bar no arm has ever cleared)?
- **F2:** does deliberate calibration beat the lucky draw (calibrated model ≥ mr2_elem5's per-fold
  scores, paired)?
- **F3:** do the gains survive per-fold amplitude refits (the pilot's robustness convention)?
- **F4 (secondary):** what happens in 200–500 Hz (the band where amplitude-θ gains live; no bar,
  report)?

Falsification of any of F1–F3 is a valid outcome; **F0=FAIL forces the "report, do not deliver"
path.**

## F0 verdict rule (verbatim, pre-registered)
PLAUSIBLE-MECHANISM (deliverable as a model correction) / EFFECTIVE-PROXY (usable as a labeled
calibration device, NOT a claimed physical correction) / UNPHYSICAL (report, do not deliver).
Written with evidence BEFORE the calibration results are known — the checker verifies F0's file
predates the first calibration score.

## Operational definitions (fixed here, before science)
- **Score** = P1′ exact-basis LODO held-out per-drive median per-channel correlation, mean over the
  4 folds (quantity_contracts.md). A1 reference = pinned study exact folds (sub-200 mean +0.1137).
- **F1 test:** paired per-fold deltas (calibrated − A1) on sub-200 under the STANDARD convention;
  MET iff mean ≥ +0.05 AND mean ≥ 2×SE, SE = std(deltas, ddof=1)/√4. The refit-convention delta is
  reported alongside (F3's business, not F1's).
- **F2 test:** paired per-fold deltas (calibrated − mr2_elem5), same convention pairs compared
  like-for-like (standard vs standard, refit vs refit). MET iff mean ≥ 0 under the standard
  convention (the card's "≥ per-fold scores, paired"); the SE and both conventions are reported.
- **F3 test:** MET iff the calibrated model's refit-convention delta vs A1 remains ≥ +0.05 AND
  ≥ 2×SE (the same bar F1 uses, under the refit convention; the pilot's robustness reading).
- **F4:** the same table on 200–500 Hz; NO bar, report only.
- **Controls (scored identically, pre-registered):** A1; mr2_elem5 as-is (pilot numbers pinned +
  identity re-score through this pipeline, bar |Δ| ≤ 0.01); random-parameter control — same region
  set, parameters drawn from the priors, seeds 20260720+i for draw i∈{0..5}, n=6, standard
  convention (+ refit on the best draw; decisions_log D0-E). **Deliberate calibration must beat its
  own prior draws** (calibrated ≥ best random-prior draw on paired folds), else the "structure" is
  the prior, not the calibration — this is reported inside F2's block.
- **Sampler:** NUTS honestly attempted on ≥1 fold's ≤12-dim formulation posterior (projected
  differentiable forward; decisions_log D0 §4). Convergence gate = AGENTS defaults (R-hat ≤ 1.05,
  ESS ≥ 200, divergences < 2%, 4 chains, all variables). Non-convergence ⇒ YELLOW + labeled MAP
  fallback + Identifiability Gate; never called "NUTS active".

## What would make this the wrong question
If the D0-J frozen-basis projection is too crude to rank φ candidates (reduced→exact gap comparable
to the fold SE), deliberate calibration through it degenerates to noisy search — the packet must
then say the calibration engine, not the physics, limited the answer (the gap is measured per fold
via enrich self-consistency and reported).
