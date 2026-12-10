# assumptions_ledger — FORMULATION CALIBRATION (values, units, rationale, source, sensitivity)

## Inherited unchanged (source: pilot/study ledgers, read-only; re-verified not re-derived)
| item | value | source |
|---|---|---|
| Dev drives (LODO folds) | m_xpos_990x, m_zpos_990z, m_ypos_990y, m_zpos_900z | study Gate-W caches |
| Vault | m_xy_990xy NEVER read (not ticked at dispatch) | card + D0 |
| Coherence mask | median in-band ≥ 0.6 | study Q1 |
| Baseline FEM | remesh model, 67,683 nodes, ~399,510 reduced DOF | fem_remesh |
| θ (9 groups) | study A1 survey θ_MAP frozen during calibration; pilot standard convention at scoring | D0-A |
| θ prior (refit stage) | lognormal σ=0.25 on θ_total; σ_e=0.5 dex; 5 starts seed 20260716 | pilot finalist addendum |
| Damping ζ | measured survey per-mode (~0.4–2.5%), interp; band-median above 257.6 Hz; FIXED | survey table |
| Eigensolve | sparse shift-invert eigsh, σ_shift=−1e3 (rad/s)², k=200, float64, BLAS pinned 1 | study/pilot |
| Windowed forward 𝒲 | wide_forward.py verbatim (+ JAX port, V-gate V3 ≤1e-8) | study |
| Score | P1′ per quantity_contracts.md | study |
| Frequency grid | measured 2.03 Hz bins, 45–500 Hz certified; calibration band 45–400 Hz | study; card §3 |

## NEW this card — calibration parameters and priors (numbers fixed BEFORE science)
| item | value (units) | rationale |
|---|---|---|
| Region set | {601 center box, 401 cross-beam plate, 302 bracket plate} + ≤3 F0-selected (rule D0-D; final set written in out/f0_verdict.json BEFORE calibration) | card §3 |
| br_scale_g prior | LogNormal(ln 1.0, σ=0.15), hard clip [0.7, 1.4] (dimensionless bending-inertia multiplier on 12I/t³) | σ=0.15 ⇒ 95% ≈ [0.75, 1.34]: the range a plausible unmodeled doubler/land/rib budget supports on these plates (F0 §2.3(b) quantifies from drawings; pilot winner 1.23 is ~1.4σ — reachable, not presumed); clip = pilot V-gated operator domain |
| ts_t_g prior | Uniform(5/6, 5.0) (dimensionless TS/T shear factor; 5/6 = Mindlin default = NO-EDIT, 5.0 = Kirchhoff-limit cap) | D0-B; includes "knob off"; upper = pilot menu cap |
| NUTS transform | z_br = ln br (Normal prior); z_ts = logit((ts−5/6)/(5−5/6)) (uniform via transform) | standard unconstrained reparam |
| σ_e (calibration) | 0.5 dex FIXED | pilot finalist convention; order of realized model-form floor |
| Gain | one global per TRAIN drive, profiled (mean offset) | program gain convention |
| NUTS | NumPyro, 4 chains, 1000 warmup + 1000 samples, target_accept 0.9, float64, seed 20260720; fold 1 (held-out m_xpos_990x) | AGENTS default sampler; D0-H |
| MAP (all folds) | L-BFGS-B on the same objective+prior, ≥5 starts: prior mean, mr2_elem5 values (601/401/302 legs), + 3 seeded draws (rng 20260720), maxiter 200 | deterministic, seeds recorded |
| Random-prior control | 6 draws, seeds 20260720+i, same region set, standard-convention scoring (+ refit on best; D0-E) | card §3 control (iii) |
| Projected forward basis | A0_wide__enr (study A1 exact-at-θ_MAP enriched basis, r≈194), read-only | D0-J; incumbent anchor |
| Affine split | K_pid(br,ts) = K_m + br·K_b + ts·K_s (exact for MITC4/DKT: Db ∝ br, Ds ∝ ts; fe_core L116–184) | V-gate V1 machine-precision check |

## Data counts
4 dev drives × ~100–130 coherence-usable channels × 2.03 Hz bins; single build, single campaign; NO
test-to-test/build-to-build variability available or modeled (stated limitation, inherited).

## Inferred vs fixed
- **Inferred:** ≤12 formulation params φ (posterior if NUTS converges; else per-fold MAPs, labeled);
  at scoring: survey θ_MAP per candidate (deterministic); refit stage θ′ per fold (deterministic MAP).
- **Fixed:** ζ (measured), mass (formulation edits are stiffness-only), 𝒲, gain convention, priors
  above, region set (after F0), seeds.
- **Latent, NOT inferred:** model discrepancy beyond φ (absorbed by the shape-only metric); forcing
  uncertainty (H1, force-referenced); θ posterior spread (only φ is sampled; θ stays at MAP
  conventions — a stated structural limitation).
- **Pre-registered ablation (allowed by card, run only if budget permits AFTER main table):**
  co-calibrate 9-group θ jointly with φ on one fold, labeled `ablation_cotheta`, never mixed into
  the main table.

## Sensitivity priorities
1. Winner's-curse gap: calibrated vs the +0.185 lottery number — the F1 bar is vs A1, not vs 0.185.
2. Fold instability (4 folds; +Z(990) historically hostile) — per-fold deltas printed everywhere.
3. Prior σ on br (0.15): one-fold sensitivity re-run at σ=0.30 if budget permits; else logged gap.
4. Reduced→exact gap (D0-J risk): measured per calibrated fold; if ≥ fold SE, stated as the limit.
