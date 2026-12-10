# Stage-0 assumptions ledger

Only Stage-0 assumptions were exercised. No Bayesian prior became a posterior.

| ID | Quantity | Value/distribution | Units | Source/rationale | Fixed/inferred/not inferred | Uncertainty class | Sensitivity priority |
|---|---|---|---|---|---|---|---|
| A01 | Sample rate | 10,000 | Hz | Raw time column, all 13 CSVs | fixed/verified | observation grid | low |
| A02 | Response axis | shield-normal / FEM global X | - | Andrew 2026-06-11 answer A5 | fixed | coordinate convention | high |
| A03 | Response units | acceleration | m/s^2 | CSV header | fixed | observation convention | high |
| A04 | Input measurement | absent in all records | - | two columns only: time, acceleration | fixed/verified | forcing uncertainty | highest |
| A05 | Independent structure builds | 1 | build | one MPL stand; no rebuild ensemble | fixed/observed | build variability | highest |
| A06 | Independent acoustic runs per location | 1 | run/location | one sequential record at each response | fixed/observed | test/run variability | highest |
| A07 | Acoustic source relation | same reported speaker position/volume, sequential clocks/realizations | - | frozen run mapping answer A7 | fixed; gain not inferred | forcing/run uncertainty | highest |
| A08 | Smooth acoustic forcing-color nuisance | 1.5, 3, 6; admission at 6 | dB amplitude standard deviation | conservative sensitivity because input spectrum was not recorded | generated nuisance, not inferred | forcing/run uncertainty | highest |
| A09 | Scalar acoustic run gain | removed by centering each 5-90 Hz log spectrum | natural-log amplitude | exact nuisance projection; does not remove frequency-dependent source drift | projected, not inferred | forcing/run uncertainty | high |
| A10 | Tap window | maximum 2.5; minimum 0.75; next-event guard 0.05 | s | frozen D40 event-contamination repair | fixed | observation processing | high |
| A11 | Tap window/detrend/overlap | Hann / mean / none | - | finite transient; one spectrum per registered hit | fixed | observation processing | medium |
| A12 | Acoustic estimator | 8 s Hann Welch, 50% overlap, constant detrend | s, % | predecessor audit; 0.125 Hz grid | fixed | observation processing | medium |
| A13 | Admission band | 5-90 | Hz | avoids the unmodeled ruler-dominated low edge and valve-frame modes above clean band | fixed | discretization/model discrepancy | high |
| A14 | Sparse diagnostic band | 5-35 | Hz | predecessor found dense nearest-mode matching uninformative above about 35 Hz | fixed; diagnostic only | matching uncertainty | high |
| A15 | Stage-0 damping | zeta = 0.03 | fraction critical | predecessor pseudo-FRF convention; used only to extract modeled transfer peaks | fixed, not inferred | structural/damping assumption | medium-high |
| A16 | Feature peak rule | prominence 0.08 of normalized maximum; separation 1.5 | fraction, Hz | frozen before calculation; location-specific transfer features | fixed | feature/matching uncertainty | high |
| A17 | Feature distance cap | 10 | percent relative frequency | prevents one unmatched feature dominating; symmetric both directions | fixed | score definition | high |
| A18 | Resampling / null | 400 observable resamples; 2,000 null batches; seed 20260720 | draws | precision/runtime trade; frozen config | fixed | Monte Carlo uncertainty | medium |
| A19 | B0/B2 comparison | B0 nominal; B2 at documented D43 demonstration scalars | - | frozen predecessor artifacts | fixed validity menu | model-class definition | highest |
| A20 | Four stress perturbations | shield t 0.5x; compliant feet; white box removed; valve assembly removed | mixed | deliberately distinct power-test menu, not later physical proposals | fixed validity menu | model-form uncertainty | high |
| A21 | Model discrepancy | not inferred; observable uncertainty acts as the Stage-0 floor | feature %, log amplitude | no likelihood/posterior allowed before validity GREEN | not inferred | model discrepancy | highest |
| A22 | QOI uncertainty | not evaluated | - | Stage-0 stop | not inferred | QOI uncertainty | not applicable |

The dominant sensitivity is the missing synchronized input and independent setup replication. The acoustic
conclusion already uses the most conservative 6 dB forcing-color arm. The tap conclusion is closest to the
gate, but B0-B2 remains only 1.52x empirical uncertainty versus the required 2x.
