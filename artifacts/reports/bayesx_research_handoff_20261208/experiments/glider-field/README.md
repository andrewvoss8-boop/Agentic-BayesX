# Inferring mid-wing bending during the glider test

We used the complex accelerometer signal recorded during each hammer test to predict the peak amplitude at the hidden right mid-wing bending gauge. Gauge 112 had never been opened for this analysis or the preceding test at gauge 102. The preceding test motivated the follow-up. This time both estimators saw the motion from the drive they were asked about. That makes this a test-time virtual sensor.

| Allowed sensors | Single-force reconstruction | FE state conditioned with additional stochastic modal forces |
|---|---:|---:|
| Fuselage only | 19.23 dB | 17.91 dB |
| Fuselage and outer right wing | 17.29 dB | 17.14 dB |

The entries are median absolute peak-amplitude errors on the archived internal signal scale, first across hammer directions at a site and then across eight sites. With two sensors the field's median absolute peak-frequency error was 1.43 Hz and its peak-amplitude error of 17.14 dB corresponds to a factor of 7.2. The median alone hides severe failures. At drive node 28 the two-sensor amplitude errors were 171.04 and 35.83 dB. A nearly unobservable transfer in the nominal model can make input reconstruction unstable. The extreme values are retained in the score. No physical section-load interval was validated.

Both methods use the same released eigenvectors, 2% damping, two gauge/acceleration observation operators, regularisation and input directions. A common multiplier on both observed motion and strain cancels in this comparison. A difference between their channel transfer functions or a frequency-dependent distortion can still affect it. The original archive’s internal acceleration and a separate calibrated reference system disagree, so the results do not isolate structural model error. The covariance in the second method is a prescribed model of uncertain forcing. The hidden data did not estimate it.

The target is at y = 0.863 m inside main-spar element 2007. The static calibration coefficient for the right middle station was 0.26935 N·m per microstrain. The first sensor is on the fuselage and the second is at the right outer station near y = 1.66 m. For each of 451 frequencies the single-force computation was independently checked against the scalar complex least-squares solution. All 60 peaks were fixed before decoding the target response. The saved predictions have SHA-256 `6f07326cfbe837a9285d717b646105b01c085957f3bde86746fd05a35c2602e3`.

[Protocol and derivation](protocol.md) · [Predictions](predictions.json) · [Scores and every direction](scores.json) · [Glider data sources](../glider/README.md)

To reproduce, use NumPy and SciPy. Give `field.py predict` the directory produced by the sibling glider fetch and the authors’ `LoadCalib.mat` using `--calibration`. Run `field.py score` with the same directory and the saved prediction SHA-256 using `--seal`. The first pass reads acceleration records only. The second reads the hidden gauge.
