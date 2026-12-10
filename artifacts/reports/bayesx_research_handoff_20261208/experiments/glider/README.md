# Diana 2 glider — hidden inner-wing bending

**The absolute-amplitude comparison failed its scale check.** A conventional update and a Bayesian update gave effectively the same peak predictions at the hidden gauge. Both drove the common observation gain to its −18 dB lower bound and damping to its 6% upper bound in all eight held-drive-site folds. Adding an independently chosen motion sensor changed the aggregate error by 0.02 dB or less. At this stage the result tests an entire chain of instrument units, section recovery and model assumptions. It cannot identify how much information the glider's acceleration data contain about its bending loads.

## Results

Peak from 5 to 50 Hz. Score is the median absolute magnitude error in dB, first across directions at the same site and then across eight sites. Positive bias means the prediction exceeds the archived measurement. The model uses the authors' previously correlated FEM. The columns below represent exported amplitude comparisons, conditional on a common input scale.

| Prediction | Fuselage vertical acceleration | Fuselage plus selected vertical acceleration |
|---|---:|---:|
| Nominal, with assumed 2% damping | 72.32 dB | 72.32 dB |
| Conventional least-squares update | 45.13 dB | 45.15 dB |
| Bayesian posterior median | 45.14 dB | 45.15 dB |
| Nominal 90% interval covering the measured peak | 0 of 15 | 0 of 15 |
| Median full interval width | 19.77 dB | 19.74 dB |

Every site had positive median bias. All 15 data points come from a single aircraft and a single hidden gauge. Bias across sites for the Bayesian base ranged from 40.74 to 53.23 dB. In the second arm the chosen sensor was the left or right horizontal-tail tip (node 23 or 26), depending on which hammer site was reserved. The rule selected the strongest vertical response unexplained by the fuselage signal in development tests. A sensor responding strongly to a tail mode can be a poor sensor for wing-root bending.

## What was actually updated

The calculation uses all 30 mass-normalised eigenvectors from the released MSC Nastran normal-modes run, including six rigid modes. It estimates a global stiffness multiplier, an elastic damping ratio and a common magnitude gain using development accelerometers. It propagates the resulting mode amplitudes to the main spar at y = 0.409 m and recovers section bending moment using the released EI of 5,103 N·m² and cubic beam interpolation. It converts that moment to a predicted reading for bridge 102 using the separate, static right-inner-wing calibration. Model reduction, a nearest-node rigid offset, recovery from the main spar alone and use of a static bridge calibration all affect this prediction. The maximum nearest-grid distance was 4.4 cm for the hammer sites and 8.2 cm for motion sensors.

The point estimate and the Bayesian grid share the same forward evaluations and peak features. The Bayesian treatment uses weakly informative parameter priors and a site-weighted Gaussian working likelihood. Its predictive intervals add a fixed 6 dB discrepancy. It does not implement a spatial statistical FEM discrepancy field or an independent joint model. A nearly identical posterior median and point estimate at a parameter boundary is consistent with a misspecified observation model.

## Why these numbers cannot certify loads

The internal Universal File Format export labels the response in microstrain and leaves the force-denominator unit blank. The paper describes how force entered its frequency-response estimator, but that description alone cannot establish the numerical force units in the archived internal curves. The nominal and updated errors therefore cannot be interpreted as physical moment-per-newton errors. The published static calibration residual is independent evidence about the gauge. It does not establish the dynamic force scale. [Ground-test paper, §§3–5](https://www.mdpi.com/2076-3417/16/1/34) · [Calibration file check](../../notes/diana-archive-check.json)

A practical aerospace workflow should stop an absolute-load claim when all folds hit the same gain and damping limits. Fix the observation chain on independently calibrated development channels before committing a fresh target. Expanding the gain range on the already-revealed gauge could make the numerical score smaller while leaving the load claim unvalidated.

## Reproduction and split integrity

The [protocol](protocol.md) and [predictions](predictions.json) were hash-locked before scoring. All strain channels were excluded from training and sensor selection, and the reader opened only gauge 102 during scoring. Every hammer direction at each reserved physical drive site stayed outside that fold's fit and sensor choice. The earlier Dutch study used the ground-test campaign to correlate the starting FEM, so these are holdouts for our additional update. There is no independent aircraft replicate in this comparison. Source data are provided by Andres Jürisson, Bart Eussen, Coen de Visser and Roeland de Breuker, CC BY 4.0. [Versioned ground-test data](https://doi.org/10.4121/2c7ef9a5-d749-4b82-a63e-bde7d15d213e.v2) · [Companion flight and calibration data](https://doi.org/10.4121/0c3fcef0-5b63-480c-ae40-3ff726c657e9.v1)

Run with Python, NumPy and SciPy. Select a scratch data directory. The fetch reads selected compressed members and verifies lengths and ZIP CRCs. The source tree stores no raw curves.

```sh
python fetch.py /path/to/scratch
python run.py predict /path/to/scratch
python run.py score /path/to/scratch --sealed-hash HASH_PRINTED_BY_PREDICT
python verify.py /path/to/scratch
```

Original prediction-file SHA-256 was `d9240484e8f398af7193ae84f0f5764a60c7047f51b7bd2f71e418785e4ba7b4`. The [score file](scores.json) retains each individual direction. Independent checks reproduced the site-weighted score arithmetic, the 15-direction/eight-site design and the coverage counts. The bending operator produced zero moment on a rigid field and the expected EI moment on a unit-curvature field.

## Independent check against the force-calibrated instruments

The companion reference file supplies explicit g/N units, physical drive directions and a 0.25 Hz grid. I verified the full extracted ZIP member against its CRC and compared eight nominally matching vertical wing stations within 2 cm on both acquisition systems. For all 120 sensor–direction pairs I converted the reference g/N to m/s²/N and compared spectra at the 91 common frequencies between 5 and 50 Hz. Pairs are related by shared hardware and drive. The reference-to-internal band-RMS ratio was **81.04 dB** at the median, with a 10th–90th percentile range of 74.81–89.43 dB. The median correlation between log-magnitude curves was 0.42. The nominal FEM-to-reference band-RMS ratio was +0.23 dB at the median (−9.01 to +3.82 dB over the same percentiles). These differences locate a serious inconsistency in the chain between the two exports. They do not establish a strain correction, since an accelerometer-to-accelerometer comparison cannot calibrate a strain bridge. [Matched motion records](cross-system.json)

## Fresh test on the calibrated system

I froze a second prediction for upward acceleration at external right elevator-tip node 23. This target was absent from the 120-pair diagnostic. All tail measurements were excluded from training and selection. I used the reference system's measured input forces and motion outputs, its geometry, the same eight held drive sites and 15 unique directions, and the same model and priors as in the strain experiment. The measured 5–50 Hz peak ranged from 3.81 to 66.64 m/s²/N, depending on the hammer input.

| Predictor | Fuselage +Z only | Fuselage +Z and one wing +Z |
|---|---:|---:|
| Nominal FEM, site-median absolute peak error | 4.31 dB | 4.31 dB |
| Conventional update | 5.29 dB | 5.29 dB |
| Bayesian posterior median | 5.30 dB | 5.35 dB |
| Measured peaks within nominal 90% intervals | 13/15 | 13/15 |
| Median total 90% interval width | 19.74 dB | 19.75 dB |

The extra-sensor rule selected left wing node 20 in every fold. The two missed directions, 6 −Z and 14 −Z, produced measured peaks near 8 m/s²/N. The two-sensor posterior predicted approximately 32 and 30 m/s²/N for those directions. The interval upper-to-lower ratio was about 9.7. This experiment gives no improvement over the nominal model, while the comparison cleanly distinguishes an independently force-calibrated accelerance prediction from the failed hidden-strain amplitude check. [Prespecified external control](external-protocol.md) · [Sealed predictions](external-predictions.json) · [Per-direction external scores](external-scores.json)

**A symmetry error dominates the fitting objective.** In every calibrated fold the fitted global gain reached **+18 dB**, opposite to the internal-export fit, and damping reached 6%. The model has identical wings. A sideward hammer blow on its centreline should produce vanishing vertical motion on the same centreline by symmetry. For inputs 28 −Y, 29 −Y and 31 −Y, nominal fuselage vertical response was **167–188 dB below the corresponding measured band peaks**. The nominal model at that same sensor, for vertical drives, had band-median errors of −3.1, +2.9 and +0.8 dB. Treating a model zero as a precisely measured log amplitude gives those lateral cases enormous weight. It pushes a common gain upward even when it damages predictions elsewhere. The measurements alone cannot distinguish real left/right asymmetry, axis or position offsets, suspension coupling and the instrument noise floor. A useful follow-up would derive a noise floor from repeat hits and model the axis/geometry uncertainty before fitting. The published scores retain these cases. [Training-channel diagnostic](external-training-check.json)

To reproduce the independent diagnostic and external control, run `check_reference.py /path/to/scratch`, `compare_systems.py /path/to/scratch`, `external.py predict /path/to/scratch`, then `external.py score /path/to/scratch --sealed-hash HASH_PRINTED_BY_PREDICT`. The original external prediction SHA-256 was `091c7835430c698265027831383483b957b4f8934956cb3a8771a70a7b6115e7`. The public archive contains two reference measurements labelled 28 −Y. The control averaged those complex responses as specified in advance.

## Removing the three impossible training responses

A follow-up removed only the three centreline lateral-drive/fuselage vertical-response pairs from the fitting likelihood. It kept all held-out directions in scoring. In the original calibrated experiment, every conventional fit exhausted the +18 dB gain allowance. After removing those pairs, the base fits used +7 to +9 dB and the two-sensor fits used +6 to +9 dB. The median frequency multiplier moved from 0.90 to 0.98 in both arms. Base damping still saturated at 6%. Two-sensor fitted damping ranged from 3.65% to 6%. [Training-only sensitivity](symmetry-ablation.json)

| Target and sensors | Original → revised Bayesian median absolute error | Original → revised 90% coverage | Upper-limit exceedances, original → revised |
|---|---:|---:|---:|
| Right elevator tip 23, fuselage sensor | 5.30 → 5.57 dB | 13 → 14 of 15 | 0 → 1 |
| Right elevator tip 23, fuselage and wing | 5.35 → 3.19 dB | 13 → 15 of 15 | 0 → 0 |
| Aft fuselage 4, fuselage sensor | 15.05 → 5.41 dB | 2 → 12 of 15 | 3 → 3 |
| Aft fuselage 4, fuselage and wing | 14.21 → 7.23 dB | 2 → 12 of 15 | 3 → 3 |

The elevator comparison is retrospective. Its two-sensor conventional error improved from 5.29 to 3.63 dB, while the smallest cushion between the measured peak and the Bayesian upper limit decreased from 9.20 to 1.09 dB. The modified method also scored an unopened target, the vertical aft-fuselage response at node 4. Both original and modified predictions for node 4 were sealed before decoding its values. The nominal model's equal-site median error there was 5.64 dB.

**The revised two-sensor model covered each of the 12 other directions at the aft fuselage and missed all three centreline lateral drives.** The observed peaks for those three directions were 1.11–4.90 m/s²/N. Its upper predictions were only 1.61–2.59 × 10⁻⁸ m/s²/N. The tiny values are consistent with numerical remnants of symmetry. Removing three misleading residuals improved the fitted parameters, but a common stiffness multiplier, damping and gain still cannot generate the missing response. Any aerospace workflow using this model needs to account for the observed cross-axis coupling, or explicitly carry the unresolved response into the decision margin. The wider test campaign and correlated starting FEM are shared across both targets. [Sealed sensitivity protocol](symmetry-protocol.md) · [Predictions](symmetry-predictions.json) · [All physical target scores](symmetry-scores.json)

To reproduce the sensitivity analysis, run `symmetry_ablation.py /path/to/scratch`, `symmetry_transfer.py predict /path/to/scratch` and `symmetry_transfer.py score /path/to/scratch --sealed-hash HASH_PRINTED_BY_PREDICT`. The original sensitivity prediction SHA-256 was `30d07f8e59030fecbcc83e82a4211901a714c24b8af89909702b79d96b729fef`.
