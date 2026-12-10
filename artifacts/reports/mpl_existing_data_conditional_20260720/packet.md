# Human-review packet — MPL existing-data-only conditional ensemble (mpl_existing_data_conditional_20260720)

**Status: YELLOW — existing-data-only, no external validation.** Overall has a YELLOW ceiling by construction
(no untouched validation regime exists; the predecessor Stage-0 discrimination gate remains YELLOW). Every
model weight below is a **loss-tempered** plausibility weight, never the probability a model is true. The
checker verdict is in `checker_report.json`; this packet claims nothing stronger.

## 1. Method summary (read this first)

- **Data and independent replicate count:** 13 response-only CSV records from ONE physical MPL stand build;
  10 kHz sampling; time + one acceleration channel per file; shield-normal/global-X convention; **no force
  channel, no simultaneous output pair, no shared clock**. Tap hits and Welch frames are within-run repeats,
  not independent builds/tests. One acoustic run per location. No true untouched vault (all records were
  inspected by the frozen predecessor). Ruler records (4) are registered but **unused** — no V-gated
  ruler/clamp forward model was frozen before scoring.
- **Observable:** response-only tap transfer FEATURES. Each observed peak set (15 excitation→response paths,
  5 response families) is compared with the peak set of the modeled **transfer accelerance for the same
  excitation and response location** (0.4 Hz grid, 5–90 Hz, ζ=3%). Never compared with an undriven
  eigenfrequency list; never calibrated-FRF, phase, coherence, amplitude, or apparent mass.
- **Loss (feature usage, not whole-curve):** L = equal-response-family mean symmetric nearest-feature percent
  distance, both directions, capped at 10% (quantity contract Q3/Q4). Whole-curve fitting is used nowhere in
  the tap arm; the acoustic robustness arm uses whole centered log spectral shapes (Q7).
- **Generalized-Bayes equation:** p_tau(θ|D,M) ∝ p(θ|M)·exp[−L_train(θ,M)²/(2·τ_fold²)], with the hard floor
  τ_fold = max(0.7171801071%, fold q95) — realized values 0.717–0.876% per fold. This is a loss-tempered
  generalized posterior, **not** a physical measurement likelihood.
- **Inferred:** six log stiffness multipliers (K_shield_bend, K_shield_mem, K_beam_wall, K_beam_rest,
  K_plate_bend, K_bush_joints), prior log θ ~ Normal(0, 0.12) (legacy engineering scale, not informed by these
  scores). **Fixed:** masses, damping ζ=3% (repeated 1%/5%), class-defining scalars (D43, feet springs,
  shield-attachment 0.5), all feature-extraction settings, the menu. **Not inferred (latent/nuisance):**
  force amplitude/spectrum, per-path gain, phase, coherence, damping, acoustic forcing color (carried as a
  1.5/3/6 dB smooth nuisance instead).
- **Sampler and why NUTS/HMC is not used:** the exact peak extraction + set matching is non-differentiable, so
  the No-U-Turn Sampler is deliberately **not** used and nothing here is "NUTS"; the observable was not
  smoothed to enable it. Primary sampler = Transitional MCMC (TMCMC): 150 particles, adaptive CoV≈1 tempering,
  systematic resampling, 5 MH move steps/level (D6), seeds {101,102,103}, per class×fold. Known-answer test
  PASSED after two honest failures (D5 criteria revision with strain-energy evidence; D6 mixing fix; both
  attempts preserved in `out/sampler/`).
- **Splits:** five leave-one-response-family-out folds (electronics-box left+right grouped). This is
  **repeated-data cross-validation**, never "unseen"/"untouched" — there is no vault and `out/query_log.jsonl`
  is empty (zero adaptive queries).
- **Menu (frozen pre-score):** B0 nominal, B1 = B0+update, B2 = documented D43 split-mount + update,
  M1 = feet-boundary representation, M2 = shield-attachment connectivity, plus validity-only negative controls
  N1 (half shield thickness), N2 (white box removed), N3 (valve assembly removed) — controls can never be
  finalists. All V-gates GREEN (identity vs predecessor ≤5.3e-8 rel; RBM residuals <1e-9; crossing-robust
  perturbation trace checks; 0.4→0.2 Hz feature shifts ≤0.4 Hz). Menu/discrepancy sensitivity in §4.

## 2. Headline result — plausibility set, not a preference

> **The existing records support this plausibility set; they do not resolve a unique model beyond empirical
> and forcing uncertainty.**

- Mean held-out feature loss [%] (5 folds): **B2 7.16**, M2 7.32, B0 7.38, N2 7.44, B1 7.51, M1 7.54
  (N1 6.41, N3 8.38 — validity controls, excluded). Per-fold detail: fig03, `out/scores/fold_scores.json`.
- The 2-paired-SE rule leaves **{B2}** as the formal plausibility set — but B2 is **NOT conditionally
  preferred**: it beats B1 by 2SE in only 2/5 folds (rule needs 4), predictive feature coverage is 0.04–0.36
  versus the required 0.90 for every model, the acoustic 6 dB arm reverses its direction in 2 families
  (limit 1), and the sampler is **not numerically established** (3-seed evidence ordering unstable; D7-amended
  acceptance rule; `out/sampler/sampler_diagnostics.json`). Under the τ×2 floor the B2 weight advantage
  collapses and at τ×4 it reverses toward B0 (fig04) — the card forbids calling such a direction robust.
- **Model discrepancy dominates:** every held-out loss (4.5–10%) sits 6–14× ABOVE the empirical repeat floor
  (~0.72%). The gap between models (≲0.4% in the mean) is small compared to the gap between every model and
  the data. The honest reading is a **model-form problem, not a property-tuning problem**.
- **The property update adds no conditional value:** B1 beats B0 in only 2/5 folds; B0 actually beats B1 by
  2SE in 3/5 folds — the six-multiplier update mildly overfits the training families. B2 is **not**
  distinguishable from B1 by the same rule (2/5 folds).
- **Negative-control warning (why raw loss ≠ physical truth):** the half-shield-thickness control N1 achieves
  the LOWEST raw mean loss of all nine candidates (6.41%). A non-physical stiffness reduction moves modeled
  peaks toward the observed sets more effectively than any admissible physical class. Any temptation to read
  "lowest loss = best model" dies here; that is exactly what the liveness controls are for.

## 3. Identifiability — what these records can and cannot inform

- Strain energy (fig07): the 5–90 Hz calibration modes store on average 71% in **K_shield_bend**, 12% in
  K_beam_rest, 5% in K_beam_wall, ~2% in K_bush_joints; **K_shield_mem ≤0.7% and K_plate_bend ≤0.2%
  everywhere** — both are in the load path but below the discrepancy floor (finite-perturbation
  classification in `out/identifiability/fim.json`), i.e., unidentifiable HERE due to floor, not absence.
- FIM at the realized floor: **3 of 6** parameter eigen-combinations clear the prior precision in every fold;
  the strong combinations mix shield-bend with beam groups; posteriors are broad/multimodal in raw parameters
  while agreeing in feature space — an **under-identification finding, not a sampler bug** (fig06).
- Generalized-posterior medians stay within ±0.2 log-multiplier and every 95% interval brackets 0 →
  effective-parameter shifts, if used at all, are **calibration devices**, not physical corrections (human
  judgment per the card).

## 4. Sensitivity and robustness (all in `out/sensitivity/`, `out/robustness/`)

- τ×2/×4: weights flatten then reverse (fig04); posterior medians shift up to 0.33 log-mult. Direction NOT robust.
- Prior SD 0.06/0.24: same qualitative picture; no model ordering change beyond seed spread.
- Damping 1%/5%: held losses shift −0.64…+0.53% — same order as inter-model gaps, another reason not to rank.
- Peak settings low/high and 5–35 Hz band: ordering unstable at the ≲0.4% scale of inter-model gaps.
- Grid 0.4→0.2 Hz: max feature shift 0.2 Hz; loss shift ≤0.15% — resolution adequate for these features.
- Acoustic 1.5/3/6 dB (fig08): rank agreement with tap is poor (points far off diagonal); acoustic evidence
  does **not** support the single-model reading — consistent with the predecessor's 0.27× separation.
- Reduced→exact gap ≤0.76% at finalist draws; base ordering unchanged when inflated (fig09), but note this
  gap is itself comparable to inter-model differences — a further reason the set stays conservative.
- Data-removal: worst narrowing ratio 0.52 (B2, valve fold, shield-bend direction), reproduced in 3/3 seeds;
  mechanism: removing the valve family removes its forcing-confounded single path whose flat loss contribution
  broadens the tempered posterior; with it removed the remaining families' steeper surface sharpens. Loss
  geometry, not information from deleted data (`out/data_removal_widening.json`).

## 5. Integrity, budgets, incidents

- Frozen inputs hash-verified (13 raw + predecessor locks + model); checker SHA-locked BEFORE science with
  RED-on-empty proof; zero adaptive/vault queries; eigensolve count 50/120; disk never below ~9 GiB.
- Disclosed deviations/incidents (all pre-registered in `decisions_log.md`): D4 V-gate tolerance/criterion
  correction (pre-score), D5 known-answer criteria revision (pre-score, attempts preserved), D6 sampler
  mixing fix (5 moves/level), D7 acceptance-band applied at final tempering level (post-first-print,
  disclosed), two scripting bugs fixed mid-run (paired-weights key nesting; dB key format) — neither touched
  frozen inputs, locked checker, or already-scored artifacts.
- Tufte lint: 3 advisory INFO flags (compact legends in dense small multiples; violin fills carry data; "dB"
  labels are the standard forcing-color spec). Manual full-resolution QA fixed three legibility defects
  (fig02 title overlap, fig06 row spacing, fig09 title collision) before finalization.
- Runtime: `runtime.json` — active 6,580.7 s vs elapsed 48,013.5 s (human review gaps excluded).
- Replay: `bash run_all.sh` hash-verifies inputs and reconstructs every non-raw artifact; it REUSES
  content-addressed checkpoints (nominal/reduced/TMCMC/exact npz) when present. Full recomputation = delete
  `checkpoints/` first (~2–3 h). This packet's numbers come from the full computation of 2026-07-21.

## 6. What this means for Andrew (human judgment, per the card)

1. Within the analyzed records, B2 (the D43 split-mount reading) is the least-bad physical class on tap
   features, but nothing here validates it: coverage, acoustic, floor-doubling, and sampler-stability rules
   all fail. Treat {B2} as a conservative bookkeeping label for "the D43 hypothesis is not excluded".
2. The six-multiplier property update is not worth carrying: it does not beat B0 out-of-family.
3. The dominant obstacle is model form at the feature level (e.g., the ensemble misses ~10 of 11 observed
   valve-path features, fig10) — the kind of gap property updating cannot close.
4. The technically preferred remedy remains the instrumented test named by the predecessor (synchronized
   force + simultaneous references); under the existing-data-only constraint, these bounds are the product.
