# Does the 10 dB gap persist on NASA’s modal survey?

**Yes, on the preregistered magnitude metric.** Across 262 NASA test-versus-FEM curves, the median error was **10.01 dB**. The 95% interval from resampling response nodes was **9.45–10.44 dB**. The locked code returned **NOT_SUPPORTED** for the hypothesis that the gap falls substantially on NASA’s modal-survey data. This narrows one explanation for the earlier ShockSat result. Changing from shock-campaign data and the project model to modal-survey data and NASA’s correlated model still left a typical local magnitude discrepancy of about a factor of 3.2.

The unit of analysis was one drive, response node, and response axis. For each curve, the code power-averaged both magnitudes over about 2.03 Hz and took the median absolute test-to-model difference in dB over 46.79–258.38 Hz. It then took the median across curves. The result describes magnitude mismatch over that band. It gives neither the sign of the error nor the largest underprediction.

| Locked result | Value |
|---|---|
| Curves digitized | 264, covering two drives |
| Previously disclosed drive-point curves excluded | 2 |
| Confirmatory curves passing QA | 262 of 262, spanning 76 nodes |
| Processing errors | 0 |
| NASA FEM median absolute error (M1) | 10.01 dB |
| Median correlation of log magnitudes | 0.326 |
| M1 after clipped-column imputation / including all QA cases | 10.01 / 10.01 dB |
| Frozen project FEM comparison (M2) | Unavailable after the unit-factor check |
| Preregistered negative threshold | Either M1 or M2 at least 8 dB |

**The two public drive-point examples were unusually favorable.** Their individual errors on the archive plots were 5.01 dB (11101X) and 3.53 dB (11110Y). The other 131 curves for each drive had medians of 9.88 and 10.16 dB, respectively. Across both drives, a quarter of the confirmatory curves had errors above 12.36 dB. These within-article comparisons help explain why two attractive example plots were weak evidence for a vehicle workflow.

**Why M2 is missing.** NASA’s numeric punch files supply the absolute scale for comparison with the project FEM. The frozen scorer compares *both* pilot slide curves with each of the two force decks, then requires consistency inside each deck. That includes cross-drive comparisons. The first deck gave offsets differing by 0.08289 decade, beyond the locked 0.05 limit. Comparing each slide with its own drive gives −2.26621 and −2.26903 decades, a difference of 0.00282. This is a specific implementation issue for a prospective revision. The current run preserves the registered null M2. M1 compares two traces on the same axes and uses no absolute-scale anchor.

**What the run establishes.** The two undisclosed-curve sets provide a confirmatory test for the research team's aggregate score. NASA had used impact-survey data in correlating its model. This does not constitute a blind prediction by NASA. Differences in sensors, inputs, model, and processing remain entangled across the two campaigns. An identifiability failure, incorrect local residues, interface damping, modal truncation, and processing mismatch remain competing explanations. Vehicle or assembly-to-assembly prediction requires another experiment. The bootstrap interval describes variation across responding nodes on this one article under these two drives.

## Reproduction and quality checks

The pinned GitHub commit is `3cf9db18b9abf7bdd2ba78095afb6585a84b7289`. Two HTTP byte ranges retrieved the 268 planned Tier 4 members (264 PNGs, two run decks, two punch files). Every uncompressed length and CRC-32 matched the pinned directory. The eight locked files matched their SHA-256 values, and regenerating the project FEM predictions reproduced the frozen array digest. The scoring script ran with its default confirmatory settings. [Pinned study](https://github.com/andrewvoss8-boop/Agentic-BayesX/tree/3cf9db18b9abf7bdd2ba78095afb6585a84b7289/artifacts/reports/shocksat_burst_survey_foundation_20261116)

- [Untouched per-curve and aggregate output](tier4_results.json) · [Scorer stdout](tier4_stdout_dec06.txt)
- [Provenance and commands](provenance.json) · [Per-member checksums](raw-input-manifest.json) · [Preregistration](prereg_gated_analysis.md)
- [Full upstream checker](checker_report.json) · [Checker stdout](checker_stdout_dec06.txt)

The full workspace checker returned 14 green, four yellow, and zero red gates. It reuses November’s recorded unit-test and rehearsal outputs. The digitizer previously met its metric-level test and missed a curve-level tolerance. The damping estimator still needs work, and the burst data and their separate gates F1–F5 remain unevaluated. Two NASA image panels were visually checked for two stacked panels, black test vs red FEM traces, an identifiable magnitude axis, and a right-hand legend. The locked verdict concerns Tier 4 alone.

## Frequency and location

A descriptive band check reproduced all 262 full-band M1 values to within 0.000000001 dB. The median of the per-curve errors was **8.52 dB from 46.79 to 150 Hz** and **12.74 dB from 150 to 200 Hz**. These are the frequency strata specified in November.  [Per-curve band results](band-diagnostics.csv) · [Band audit code](band_audit.py)

An original example plot was selected by closeness to the overall median error. The upper panel shows phase and the lower panel shows accelerance magnitude. The black test and red FEM traces often differ in resonance height and position. [NASA comparison plot](representative-nasa-curve.png)

## Post-hoc unit check, December 7

We tested the suspected deck-pairing issue separately, using each pilot slide's own excitation to estimate the unit conversion. The two offsets agree within 0.00282 decade. Applying their mean to the archive plots still leaves **zero of 262** eligible absolute-amplitude checks inside the pre-existing 0.10-decade tolerance. The fractional residual lies between +0.316 and +0.323 decade across all curves. Its stability suggests a common scale difference worth tracing through the punch-file units, the slide figures and the archive figures. This comparison alone cannot determine which convention is authoritative. Every full-band NASA-versus-NASA M1 was reproduced. The project-FEM M2 is unavailable under both the locked calculation and this exploratory check. The per-row M2 values emitted internally by the exploratory script failed the anchor check and are unusable for model comparison. [Exploratory test code](exploratory_matched_drives.py) · [Anchor diagnostics by curve](exploratory-matched-drives.csv) · [Terminal result](exploratory-matched-drives.txt)


## Does distance from the drive explain the error?

The source instrumentation deck supplies Cartesian GRID coordinates for all 76 surveyed response nodes, in the common basic frame. NASA's FF_ShockSat worksheet identifies the structure levels. We joined those records to the 262 untouched scores. The November protocol named distance and upper/lower structure as descriptive strata. The 12-inch and 24-inch cut points below were chosen afterward. The unit is one response curve; several axes can share a node.

| Distance from drive | Curves | Median NASA FEM error | 11101X drive alone | 11110Y drive alone |
|---|---:|---:|---:|---:|
| Under 12 inches | 12 | 7.32 dB | 7.42 | 7.21 |
| 12 to under 24 inches | 106 | 10.09 dB | 9.85 | 10.19 |
| 24 inches and farther | 144 | 10.10 dB | 10.02 | 10.32 |

The close responses were easier on both drives. Beyond 12 inches these bins showed little further deterioration. Both inputs are near the bottom of the structure. The 162 curves in upper groups 1–7 (top disk through the aluminum side of the middle flange) had a median error of 10.24 dB. The 100 curves in lower groups 8–11 (steel side of the flange through the bottom) had a median of 9.06 dB. Material, distance, assembly detail and sensor selection vary together. These are errors between FEM and measurements under the same input. Estimating how much observing site A actually *helps* at site B requires a calibration-and-holdout experiment with matched sensor budgets.

The join uses the original archive members `FEM/FEM_20211021/Modal_Test_Instrumentation_092721.blk` and `FEM/Correlation/Instrumentation_locations.xlsx`. Each was verified by size and CRC-32. The resulting small table retains the original node ID, description, group, coordinates, drive distance and score for every response. [Per-curve table](survey-locations.csv) · [Join and summary script](location_audit.py) · [NASA source archive](https://mediaex-server.larc.nasa.gov/shocksat/FEM_and_CAD.zip)
