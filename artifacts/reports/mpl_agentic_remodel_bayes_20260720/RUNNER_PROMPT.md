# Runner card — MPL one-dispatch agentic remodeling + Bayesian updating campaign

**Status: READY FOR HUMAN REVIEW, NOT DISPATCHED.** This card defines one autonomous, long-running,
resumable campaign. One dispatch does not mean one opaque calculation: the runner advances through
pre-registered stages, checkpoints after every expensive action, and may return an honest negative when
the available data cannot support a stronger quantity.

Date issued: 2026-07-20. Successor to `mpl_twin_iteration_master_prompt.md`, incorporating the completed
ShockSat remodeling, exact-basis, Bayesian-updating, discrepancy, and adversarial-review lessons.

Workspace to create only when dispatched:
`artifacts/reports/mpl_agentic_remodel_bayes_<YYYYMMDD>/`

Read-only sources:

- `AGENTS.md`, `CLAUDE.md`, `docs/compute_protocol.md`, and this card.
- `artifacts/reports/mpl_stand_fem_rebuild_20260611/` — frozen photo/deck-derived prior model, validated
  element library, parameter blocks, deterministic D43 tuning, and its YELLOW assumptions.
- `MPL test stand/FEM/test_data_scan_20260611/` and the raw 13 CSVs under `MPL test stand/FEM/test_data/`.
- `artifacts/reports/shocksat_modelform_pilot_20260716/` — genuine model-form operators, V-gates,
  exact-basis scoring, agent-vs-random null.
- `artifacts/reports/shocksat_fullspec_exact_completion_20260716/` — fold leakage, basis mismatch, and
  finiteness lessons.
- `artifacts/reports/shocksat_formulation_calibration_20260720/` only after that active study is complete;
  if incomplete at dispatch, record it as unavailable and do not read partial science results.

Never modify those sources, their locked checkers, or the MPL raw data.

---

## 0. Mission, scope, and the one primary question

You are the autonomous runner. Execute end-to-end without routine human stop-points. Write every
non-obvious choice to `decisions_log.md` before acting. After compaction or restart, re-read this card,
`priority_deliverables.md`, `question_framing.md`, `decisions_log.md`, `RUN_STATE.json`, and the latest
checkpoint; then append a one-line goal / last decision / next action / open ambiguity entry.

### Mission

Advance a reusable pipeline that accepts:

1. an initially uncorrelated or weakly correlated finite-element model (FEM),
2. photographs/drawings and incomplete engineering metadata,
3. limited dynamic data from one or more structural conditions,

and performs both:

- **genuine model-form remodeling** — geometry, connectivity, topology, element formulation, mesh, missing
  hardware, and boundary-condition representation; and
- **Bayesian property updating** — continuous stiffness, mass, damping, attachment, nuisance, and discrepancy
  parameters where the data identify them.

It must return a held-out quantity-of-interest (QOI) trust map, not a uniformly “correlated” model.

### One primary research question

> On the MPL stand, does a closed-loop agent using genuine model-form operations plus Bayesian property
> updating predict locked held-out dynamic observations better than (a) the untouched photo-derived prior,
> (b) property-only Bayesian updating, (c) the human D43 model-form control, and (d) equal-budget random
> model-form search followed by the same Bayesian updating?

The campaign also reports two subordinate mechanism questions, without turning them into extra win
conditions:

- Does at least one genuine model-form class move held-out prediction beyond fold/query noise?
- If the agent does not beat random, is the failure caused by the action space, the diagnostic compass, or
  data non-identifiability?

An honest “data cannot discriminate,” “random ties/wins,” or “only the property update helps” is a complete
scientific outcome.

### Meaning of “any condition”

Do not claim universal extrapolation. A **condition** is a registered combination of boundary condition,
hardware configuration, excitation class/location, response location/axis, acquisition chain, and data
quality. Demonstrate transfer only across conditions present in the registry. Unobserved conditions remain
outside the validated domain.

---

## 1. Fixed baselines and arms

Freeze these before the first candidate is proposed:

| ID | Arm | Purpose |
|---|---|---|
| B0 | untouched photo/deck-derived MPL prior before D42/D43 tuning | genuinely weakly correlated starting point |
| B1 | B0 + property-only Bayesian updating | isolates the value of continuous updating |
| B2 | human D43 split-box-mount model + identical Bayesian updating | strong human-engineered control |
| R | equal-budget seeded random genuine model-form search + identical updating | intelligence comparator |
| A | diagnosis-guided closed-loop genuine model-form search + identical updating | capability under test |

Do not start from the deterministically tuned D43 model and call it uncorrelated. Do not give A a larger
operator menu, query budget, optimizer budget, or posterior budget than R. B1, B2, R, and A use the same
property priors and Bayesian machinery unless an arm-specific change is itself pre-registered and scored as
a distinct model class.

---

## 2. Stage 0 — observable-admissibility and validity gate

This gate runs before building the science checker or proposing a model. It prevents a sophisticated
campaign from answering a question the data cannot support.

Before computing any Stage-0 metric, write `data_admissibility_contract.md`, `precheck_config.json`, and
`precheck.py`. The contract defines all four candidate observable classes, data-quality calculations, the
chance/null test, and the rule that chooses or rejects an observable. Run `precheck.py` on empty outputs
(RED), hash-lock the precheck and config, and never edit them after the first validity perturbation. The
precheck is distinct from the later science checker; Stage 0 is a checked preflight, not ungoverned exploration.

### 2.1 Build `condition_registry.json`

For every raw file/record, store:

- condition ID and configuration (stand-only, ruler-coupled, mounted hardware state);
- response sensor, location, axis, sample rate, duration, and units;
- excitation type/location and whether force/input was recorded synchronously;
- whether outputs share the same realization and clock;
- replicate identity and independence;
- saturation/clipping, signal-to-noise, resolution, window, detrend, and usable band;
- train/dev/vault eligibility and reason.

No file enters a likelihood or score without a registry row.

### 2.2 Classify every candidate observable

Use the strongest legally supported class, never a stronger label:

1. **Calibrated FRF/accelerance:** synchronized measured force and response. Absolute amplitude and phase may
   be used if units, polarity, windows, averaging, and coherence pass.
2. **Simultaneous output/output transmissibility:** responses share one excitation realization and clock.
   Common input may cancel subject to the quantity contract.
3. **Repeated-source pseudo-transmissibility:** outputs were recorded sequentially under a nominally repeated
   source. The input does **not** cancel exactly; include run-to-run forcing/gain uncertainty and use the word
   `pseudo-transmissibility` on every output.
4. **Response-only spectral/modal features:** peak/cluster frequency, decay-derived damping where resolved,
   operational deflection proxies, and feature presence/absence. Never equate a peak with a natural frequency
   without extracting the predicted transfer feature from the same forward model.

The current single-accelerometer MPL acoustic records default to class 3 or 4 unless the audit proves a
simultaneous/common-input relation. The wrench-tap records have no measured force and cannot support absolute
FRF amplitude.

### 2.3 Discriminating-validity test

Before expensive work, demonstrate on a small frozen menu (B0, B2, and at least four deliberately different
model-form perturbations) that the proposed held-out observable can distinguish model classes better than a
chance/null matcher. The existing audit warns that nearest-mode matching above about 35 Hz can be
uninformative at MPL modal density. Therefore:

- use location-specific modeled transfer features or subspace/cluster quantities;
- report the Monte Carlo/random-feature null;
- reject any metric for which the candidate spread is below its measurement/matching uncertainty;
- if no admissible discriminating observable survives, stop the modeling campaign at **YELLOW** and specify
  the minimum additional test data required. Do not compensate with a more flexible likelihood.

Write `out/validity_gate.json`. The science campaign proceeds only if this gate is GREEN. A YELLOW stop is a
valid completed outcome; RED means the audit or integrity artifacts are broken.

---

## 3. Freeze the evaluation harness before science

After Stage 0 identifies the admissible observable, write:

- `priority_deliverables.md`;
- `question_framing.md` with the exact hypotheses and success criteria below;
- `condition_registry.json` and `data_split_manifest.json`;
- `quantity_contracts.md` for every feature, spectrum, posterior quantity, and engineering QOI;
- `assumptions_ledger.md` with values, units, source, fixed/inferred status, and sensitivity priority;
- `operator_registry.json` with each allowed genuine model-form operator and V-gate;
- `check_config.json` and immutable `check.py`.

Run the checker on the empty science workspace; it must return RED. Hash-lock `check.py` and
`check_config.json` together in `CHECKER.sha256`; never edit either after the first baseline score.
Preserve the Stage-0 `PRECHECK.sha256` alongside it.

### 3.1 Split protocol

Use three tiers:

- **TRAIN:** fitting, residual diagnosis, and proposal maps. The agent may see full training residual fields.
- **DEV:** scalar held-out scores only, with a hard query budget. The agent may not see dev residual maps.
- **VAULT:** one post-freeze evaluation of B0/B1/B2, random-best, and at most three A finalists. If the current
  dataset cannot form a genuinely untouched vault, say so and use nested leave-one-condition/location-out
  validation; never rename a reused split “vault.”

Hold out complete physical regimes—response location plus its tap/acoustic/ruler records—not individual
frequency bins or peaks. Keep coupled-ruler data as a condition-transfer test unless the frozen split design
assigns it elsewhere.

### 3.2 Primary score and success rule

Choose the exact proper score only after Stage 0. It must combine:

- mean/feature accuracy;
- predictive sharpness;
- predictive coverage;
- missed/extra transfer features;
- condition-level aggregation so dense spectra do not masquerade as independent replication.

Pre-register one scalar primary score with its direction and units. Report components alongside it.

**S1 — remodeling value:** A beats B1 on the DEV primary score by at least 2 paired standard errors, without
degrading the pre-registered coverage gate.

**S2 — agent intelligence:** A beats equal-budget R by at least 2 paired standard errors. A tie/loss means
the action space may work but the guidance is unproven.

**S3 — transfer:** the frozen A finalist improves in the same direction on the one-time vault or, when no
true vault exists, on every pre-registered held-out condition family. Do not claim vault validation when only
cross-validation exists.

**S4 — honesty:** removing informative data widens posterior/QOI uncertainty; all sampled posteriors used for
interval claims pass the convergence gate; exact full-model scoring confirms any reduced/search result.

A capability win requires S1–S4. Separately report whether any genuine class moves the score beyond 2 paired
standard errors, even if the agent loses S2.

---

## 4. Genuine model-form action space

Every candidate is a versioned JSON spec conforming to the harness `candidate.schema.json`. It must state its
physical hypothesis, affected entities, numerical bounds, expected modal/QOI signature, operator validation,
and complexity cost. A property-only candidate is labeled `property_only` and cannot satisfy the remodeling
claim.

Required genuine families:

1. **Connectivity/topology:** split translational/rotational mounts, change rigid/distributed constraints,
   add/remove physically plausible attachment paths, represent weld/bolt footprints, and add missing DOFs.
2. **Geometry:** photo/drawing-bounded offsets, panel flatness/warp, attachment eccentricity, dimensions, and
   mounted-hardware placement. Every range comes from measured/estimated uncertainty, not metric chasing.
3. **Element formulation:** shell transverse shear/bending treatment, beam formulation/section family,
   connector kinematics, and mass representation. Label effective proxies when construction cannot justify a
   physical correction.
4. **Mesh/discretization:** conforming local refinement/coarsening or element-order changes tied to QOI-driving
   wavelengths/features. Refinement without new physics is also a convergence control.
5. **Missing hardware/model class:** shield, brackets, standoffs, valve-frame flexibility, cable or distributed
   mass only where photographs/drawings support the class. Estimated values become priors.

Continuous property scalings—elastic modulus, density/mass, joint stiffness, damping/loss factor—belong to the
Bayesian update inside each model class. They are not counted as remodeling.

### 4.1 Operator V-gates

No operator may be scored before its validation artifact exists and passes:

- identity/no-op reproduction;
- rigid-body and constraint integrity;
- element/patch or known-answer physics;
- positive mass and stiffness sanity;
- element Jacobian/quality and no duplicate constraints;
- finite perturbation produces the expected directional effect;
- mesh/refinement convergence or bounded change;
- exact source-to-built-model provenance and reversible candidate spec.

Failed operators are documented as duds and excluded; they are never silently repaired after seeing scores.

---

## 5. Closed-loop campaign

Run three rounds unless a pre-registered stop rule fires. In each round, each track builds two candidates
from each of the five genuine families: 10 A and 10 R candidates per round, 30 per track total. If a family
is V-gate-blocked, drop it symmetrically from both tracks and report the reduced scope; do not replace it
with property scalings. Default hard budgets are 40 DEV queries per track (30 planned plus failed/replacement
allowance), 120 full-order eigensolves across search and exact evaluation, six deterministic optimizer starts
per fitted object, and posterior sampling on B0/B1/B2 plus at most two finalists per search track. One fourth
round is allowed without human intervention only if round 3 produced a class-level improvement beyond paired
uncertainty and all hard budgets still permit the same A/R quotas. A and R always use the same stratified
quota per genuine family and the same total candidate count.

For each round:

1. **Diagnose TRAIN only:** location/condition residuals, modeled-vs-observed transfer-feature map, modal
   strain energy, mode/subspace sensitivity, boundary-condition signatures, and model/data resolution.
2. **Propose:** each A candidate links diagnosis → physical hypothesis → genuine operator → expected feature
   change. R draws from the same bounded grammar and family quotas with recorded seeds.
3. **Build and V-gate:** build in the candidate's own coordinates/connectivity. Record DOF, mass, solve time,
   and source hashes.
4. **Downselect continuous parameters:** strain-energy fraction plus finite perturbations first; then the
   sensitivity Fisher information `J^T Sigma^-1 J` at the realized discrepancy floor. Report identifiable
   parameter combinations, not just raw marginal sensitivities.
5. **Bayesian property update:** fit TRAIN data using the frozen admissible likelihood. NUTS/HMC is the default
   for differentiable, plausibly unimodal continuous models. Use at least four chains and report all-variable
   maximum R-hat, minimum effective sample size, and divergence fraction. If global multimodality persists,
   label NUTS YELLOW and either use a pre-registered TMCMC route or deterministic multi-start MAP for ranking;
   MAP scores are not posterior intervals.
6. **Exact evaluation:** every reported DEV score comes from a full/candidate-own model at the evaluated
   parameter point. Reduced/projected models are allowed for search/NUTS only after validation; report their
   gap and never score them as the final result.
7. **Learn:** DEV returns scalar scores only. Append `out/round_<r>_summary.md` explaining what was learned and
   how the next round changes. The agent may not repeatedly query the vault.

### Stop rules

Stop and package the result when any occurs:

- Stage-0 validity is YELLOW;
- two consecutive rounds produce no class-level gain beyond paired uncertainty;
- query, eigensolve, disk, or runtime budget is exhausted;
- every remaining parameter combination sits below the discrepancy floor;
- the only improving edits violate physical/source bounds;
- an integrity violation occurs (RED; withdraw affected science rather than patching around it).

---

## 6. Bayesian model and uncertainty contract

The packet must show, for every arm:

- inferred structural properties;
- fixed structural assumptions;
- discrete model class;
- condition-specific nuisance parameters (source/gain, timing, run effects);
- observation noise;
- model discrepancy and its covariance/regularization;
- parameters or latent fields intentionally not inferred;
- dataset and independent replicate counts.

Keep structural properties shared across compatible conditions. Do not let a free condition-specific gain,
damping, or discrepancy silently explain away the structural comparison. Use an orthogonal/projected or
otherwise physically constrained discrepancy where it can confound calibrated parameters; sensitivity to
the discrepancy prior is mandatory.

If using response-only pseudo-transmissibility, include run-to-run forcing uncertainty. Absolute response,
apparent mass, force, or calibrated accelerance remain out of scope until measured input exists.

---

## 7. Long-running one-dispatch execution architecture

Use the reusable scaffold under `docs/lab/mpl_agentic_remodel_bayes_harness/`.

`RUN_STATE.json` is the authoritative state machine. Stages are:

`INIT → DATA_AUDIT → VALIDITY → FREEZE → BASELINES → OPERATORS → SEARCH → FINALISTS → VAULT → REPORT → COMPLETE`

Rules:

- Every stage is idempotent and declares inputs, output hashes, start/end timestamps, command, status, and
  next stage.
- Every candidate has its own checkpoint directory. Resume skips only when inputs and code hashes match.
- A model/operator/version change invalidates dependent caches even if files exist.
- Long jobs launch detached, write logs and partial artifacts, and are monitored in short intervals.
- Keep full-order eigensolves serial on the 16 GB Mac unless measured memory proves safe parallelism.
- Pin BLAS threads for small dense eigen/posterior math. Use float64 for all eigen and Bayesian calculations.
- Record `active_runtime_s` and `elapsed_wallclock_s`; active must not exceed elapsed.
- A watchdog detects stale jobs, non-growing checkpoints, disk exhaustion, non-finite output, and repeated
  crashes. It may restart a resumable command once; repeated failure becomes a documented blocker/fallback.
- No stage may edit the locked checker, frozen split, quantity contract, or prior after science begins.

One-command replay means `bash run_all.sh` reconstructs or verifies all non-raw artifacts using the same
frozen inputs. It does not mean recomputing every multi-day candidate when content-addressed validated
checkpoints are present; the packet must distinguish full recomputation from hash-verified replay.

---

## 8. Checker requirements

The checker reports every gate and overall GREEN/YELLOW/RED. **Overall must propagate science statuses:**
RED if any gate is RED; else YELLOW if any gate or pre-registered scientific criterion is YELLOW; else GREEN.
Never use “GREEN integrity only” as the overall result; conduct and science may be separate sections, but
both feed overall.

At minimum check:

- Stage-0 precheck/config integrity and its independently recomputed validity verdict;
- Stage-0 observable class and admissible claims;
- split/vault leakage and query budgets;
- A/R equal budgets and family stratification;
- property-only versus genuine model-form labels;
- operator V-gate ordering;
- finite statistics and schema validity;
- no per-channel/per-mode amplitude fitting in selection paths;
- no cross-fold fitted-object reuse;
- all-variable sampler diagnostics and YELLOW propagation;
- FIM/strain-energy/finite-perturbation identifiability artifacts;
- candidate-own exact scoring and reduced-to-exact gap;
- coverage, sharpness, mean accuracy, and data-removal widening audit;
- complexity/runtime table;
- figure source/status stamps, Tufte lint, and image-legibility QA;
- checker/config SHA integrity and replay manifest.

The checker validates conduct and recomputes verdict arithmetic independently from saved fold/condition
records. It never hard-codes an expected positive answer.

---

## 9. Required deliverables

- `packet.md` with method summary first, a condition/observable capability table, model-form trajectory,
  Bayesian model, per-arm held-out results, QOI trust map, and limitations.
- `findings.md` with S1–S4 and class-level verdicts, never stronger than checker output.
- `out/model_registry.json`, `out/operator_registry.json`, `out/query_log.jsonl`, and
  `out/verdicts.json` conforming to the harness schemas.
- candidate JSON specs and reproducible build diffs; no candidate exists only in prose.
- per-round diagnoses and summaries; A-versus-R search trajectory and complexity/runtime accounting.
- prior/posterior and held-out predictive figures, scripted and Tufte-linted after reading the skill;
  all numeric figures state run/condition/split and any invalidity on-figure or in the caption.
- run-specific graphical model and condition-transfer diagram.
- `run_all.sh`, `runtime.json`, `manifest.json`, `REUSED_code.sha256`, `CHECKER.sha256`, and
  `checker_report.json`.
- continuity updates only after completion: append `notes/runs.md`; update the relevant
  `docs/report/project_log.md` row with checker status and separate scientific verdicts. Update
  `notes/memory.md` only for a human decision or durable current-state handoff.

---

## 10. Honest outcomes and authority

You have authority to create and execute only the isolated campaign workspace. You may not replace the
canonical MPL model, change durable repository rules, acquire large external data, or claim a deployable
digital twin without Andrew's explicit decision. If a minimal new test becomes necessary, finish with a
test request specifying sensor/input channels, locations, axes, sample rate, repetitions, force levels, and
which failed identifiability/coverage gate it resolves.

The strongest acceptable positive claim is scoped:

> Within the registered MPL conditions and limited-data observable class, the agentic remodeling plus
> Bayesian property-updating pipeline improved locked held-out prediction and calibrated uncertainty over
> all pre-registered controls.

Anything broader—including “works in any condition”—requires new held-out conditions and remains future work.
