# quantity_contracts — FORMULATION CALIBRATION (P1′ copied EXACTLY from the study; D19 diff rule)

## P1′ (primary score — copied verbatim in substance from
`shocksat_full_spectrum_frf_20260714/quantity_contracts.md`, the pinned program convention)
- Per-channel Pearson correlation of log10|H| between model and measurement over the scored band,
  after a TRAIN-side FDAC frequency alignment (one scalar frequency-scale warp ρ per fold, estimated
  on the train drives only) and coherence masking (channel used only if median in-band coherence
  ≥ 0.6). **Median over channels per drive; mean over folds; fold SE = std(fold values, ddof=1)/√4.**
  Range [−1, 1]; 1 = perfect shape.
- Numerator/denominator/coordinate/excitation/BC: H = H1 accelerance-style FRF magnitude (accel per
  hammer force), free-free structure, per measured channel (point+axis) per hammer drive; model side
  from the window-matched forward 𝒲 with measured survey ζ; both sides log10 magnitude.
- Per-band split: warp/gain fit ONCE on the whole certified band per fold, then evaluated per band
  (sub-200 / 200–500). No per-band re-fitting.
- **GAIN CONVENTION (hard rule):** ONE global gain per fold per candidate (train-side mean log
  offset). No per-channel/per-mode/per-band amplitude LS anywhere in any reported metric. The
  calibration likelihood has one global gain per TRAIN drive, profiled — the arm-B convention.
- Limiting behavior: rigid-body lines below first elastic mode; resonance peaks at paired modes;
  correlation insensitive to global gain by construction (Pearson on log-magnitude).
- Reference bars: A1 exact sub-200 = +0.1137 (pinned study exact_freeze_scores); wall ≈0.34
  deterministic-update median, ≈0.70 measured-shapes reference.

## D19 CONTRACT DIFF (done BEFORE first scored use — the "diff the statistic" lesson)
My scorer IS the study's scorer by import identity: `score_exact` = the pilot `_common.score_exact`
logic calling `SW._train_warp` + `SW._grade_bands` (study `wscore_wide.py`, hashed in
REUSED_code.sha256) with graded["<band>"]["P1p"]. There is NO reimplementation of the statistic in
this workspace — any headline number that does not come through that call path is a checker RED
(exact-basis gate G03). Additionally, the mr2_elem5 identity re-score (bar |Δ| ≤ 0.01 vs the pilot's
+0.1848) proves end-to-end scorer identity on a nontrivial candidate BEFORE the calibrated arm is
scored.

## Calibration objective (search-only quantity, never reported as a score)
Negative log posterior over the 3 TRAIN drives of a fold: Gaussian residual of per-channel
log10|H1|, whole certified 45–400 Hz band, coherence-masked, σ_e = 0.5 dex FIXED (pilot finalist
convention); one global gain per drive PROFILED (mean offset); priors per assumptions_ledger.
Forward = frozen-basis projected eigh + the SAME windowed 𝒲 + survey ζ (JAX port, V-gate V3
identity ≤ 1e-8 rel vs the study's numpy forward). Units: dex² sums, dimensionless.

## Secondary quantities
- 200–500 Hz P1′ (same machinery, F4, no bar).
- Reduced→exact consistency: |exact score − projected-basis prediction| per calibrated fold, and
  enrich `spot_max_pct` (self-consistency of the enriched basis) — reported, contract: spot ≤ 0.01%.
- Identifiability: strain-energy fraction f_{i,g} = (φ_i^T K_g φ_i)/λ_i per region block on paired
  modes; FIM J^T Σ^{-1} J on the ≤12 params at the realized floor (σ_e), eigen-decomposed; LOCAL
  statements only (D17).
