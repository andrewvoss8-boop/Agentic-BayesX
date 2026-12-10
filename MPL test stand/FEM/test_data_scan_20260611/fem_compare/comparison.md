# Cursory FEM-vs-test comparison (2026-06-11)
Model: fable rev-3 nominal (out/modes_nominal.json, 183 modes <500 Hz, median spacing 1.55 Hz).
Measured: top-6 prominence peaks per tap location (features.json). Ruler bands excluded.

## Match statistic vs Monte-Carlo null
- median |nearest-mode error| of 80 measured peaks: **0.52%**
- NULL (random log-uniform peaks, 2000 draws): median 1.10% (5-95%: 0.74-1.59%)
- VERDICT: if the measured statistic is not clearly below the null band, peak-to-mode
  matching above ~35 Hz is UNINFORMATIVE at this modal density (needs shapes/FRF mass).

## Low-frequency anchors (<35 Hz, sparse band — the meaningful comparison)
| measured Hz | seen by | nearest model mode | Hz | region | delta % |
|---|---|---|---|---|---|
| 10.00 | accel @ shield middle | 1 | 11.92 | electronics_box | -16.1 |
| 11.25 | accel @ valve body | 1 | 11.92 | electronics_box | -5.6 |
| 19.06 | accel ON RULER TIP [COUPLED, flagged] | 4 | 20.65 | electronics_box | -7.7 |
| 21.25 | accel @ top-left steel beam | 4 | 20.65 | electronics_box | +2.9 |
| 21.56 | accel ON RULER TIP [COUPLED, flagged] | 4 | 20.65 | electronics_box | +4.4 |
| 25.62 | accel @ avi box left foot | 8 | 25.41 | valve_panel | +0.8 |

## Figure
`fem_compare/freq_ladders_model_vs_test.png`

## Caveats
- Model UNCALIBRATED; mounted masses are photo estimates (packet §9).
- Measured = top-6 peak picks/location; absence of a peak is NOT absence of a mode.
- Coupled-tapper peaks ruler-path filtered (Andrew flag).
## Follow-up: acoustic PSD low-band check (df = 0.125 Hz, Welch 8 s, prominence picks 4-90 Hz)
The tap top-6 picks showed almost nothing 12-65 Hz, while the model predicts a dense shield band
there. The ACOUSTIC records (better low-freq panel excitation than wrench taps at stiff points)
DO show that band:
- shield acoustic: 10.75, 12.5, 16.25, 30.88, 40.5, 46.25, 47.62, 55.75, 60.0, 66.88, 74.5, 78.25 Hz
- interface acoustic: 10.75, 12.5, 16.25, 21.62, 26.5, 29.5, 55.62, 58.38, 79.0, 83.88, 86.0, 87.88 Hz
vs model sparse-band ladder: 11.92 (ebox-on-shield), 14.90 (valve), 17.20 (shield), 20.65 (ebox),
23.36 (frame), 24.79 (wbox), 25.3-26.3, 27.2-27.9, 29.6, 32.0, 33.4 ...
READ: the UNCALIBRATED model's low-frequency ladder aligns in DENSITY and BAND PLACEMENT with the
acoustic-measured ladder (typical offsets ~5-15%, consistent with the estimated box/valve masses
and screw-spring k = the declared yellow knobs). One-to-one pairing is NOT claimed (needs
calibration + shape information); but the model is in the right neighborhood, and the lowest
measured peaks (10.75/12.5) bracket the model's box-on-panel mode 1 (11.92) — the packet's #1
ask (box mass) is exactly the knob that moves it.
CONSISTENCY: tap-window 10.0 Hz pick (df 0.31, HPF relic nearby) ≈ acoustic 10.75 Hz = same mode.
