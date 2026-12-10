# Assumptions ledger — MPL existing-data-only conditional ensemble

All values are frozen before the first observed model-to-data score. "Sensitivity priority" flags the axes most
likely to change the decision.

## Data facts (must appear near the start of every report)
- 13 records, one physical structure/build.
- 10 kHz sampling; time + one acceleration channel per CSV.
- Shield-normal / global-X response convention.
- No synchronous force/input channel; no simultaneous output pair or shared clock.
- Tap hits and Welch frames are within-run repeats, NOT independent builds/tests.
- One acoustic run per location.
- No true untouched vault: all records were inspected in the frozen predecessor.

## Priors and property update
| Quantity | Value | Units | Rationale/source | Sensitivity priority |
|---|---|---|---|---|
| Common property vector | K_shield_bend, K_shield_mem, K_beam_wall, K_beam_rest, K_plate_bend, K_bush_joints | dimensionless multipliers | six updatable stiffness groups in the frozen rebuild model | — |
| Prior (primary) | log(theta_g) ~ Normal(0, 0.12) | — | legacy engineering prior scale (2026-06 rebuild); NOT from current scores | HIGH |
| Prior sensitivity | log-SD 0.06 / 0.12 / 0.24 | — | prior-width robustness | HIGH |
| Fixed masses | model values | — | mass not inferred from response-only features | MED |
| D43 (B2) scalars | K_shield_att=0.3, K_att_ebox=0.3, K_att_ebox_rot=3.0 | dimensionless | documented human class definition (fixed, not fitted) | LOW |
| M1 boundary | fix_feet=false, K_feet_springs=1.0 | dimensionless | feet bolted to bench; boundary compliance uncertainty | MED |
| M2 connectivity | K_shield_att=0.5 | dimensionless | shield attachment connectivity uncertainty | MED |

## Damping (fixed; NOT inferred from response-only feature locations)
| Quantity | Value | Rationale | Sensitivity |
|---|---|---|---|
| Global critical damping ratio | 3% primary; 1% and 5% repeats | response-only peak positions do not identify damping | HIGH (repeat required) |

Do NOT infer absolute gain, force amplitude, phase, coherence, or apparent mass.

## Discrepancy floor (hard minimum)
- Empirical Stage-0 tap uncertainty: global 95th-percentile feature distance **0.7171801071%** = hard minimum.
- Fold-specific: `tau_fold = max(0.7171801071%, fold_q95)` from training hits.
- Required sensitivity: tau at 1x / 2x / 4x. No preference is "robust" if it disappears at 2x floor. HIGH.

## Feature extraction (frozen; reused from predecessor)
- Tap: 5–90 Hz primary band; max 2.5 s Hann windows, min 0.75 s, 0.05 s next-event guard, mean detrend;
  0.4 Hz model grid; peak prominence 0.08 of normalized max; min separation 1.5 Hz; symmetric nearest-feature
  percent distance both directions, capped at 10%; equal response-family weighting.
- Acoustic: 8 s Hann Welch frames, 50% overlap, constant detrend, 0.125 Hz grid, 5–90 Hz; subtract within-record
  mean log amplitude; forcing-color uncertainty at 1.5 / 3 / 6 dB (6 dB is the required robustness arm).

## Uncertainty types distinguished
- Parameter uncertainty (generalized posterior over the 6 multipliers).
- Observation/feature uncertainty (registered-hit bootstrap; block bootstrap for acoustic).
- Model discrepancy (the tau floor; loss-tempered generalized Bayes, not a measurement likelihood).
- Forcing uncertainty (acoustic 6 dB smooth forcing-color; missing tap force = features only, no amplitude).
- No aleatory build/test variability is available (one build; within-run repeats only).

## Inferred vs fixed
- Inferred: the six common stiffness multipliers (per updatable class, per fold).
- Fixed: masses, damping, D43/M1/M2 class-defining scalars, all feature-extraction settings, the menu.
- Not inferred (nuisance/latent): absolute gain, force, phase, coherence, per-path amplitude.
