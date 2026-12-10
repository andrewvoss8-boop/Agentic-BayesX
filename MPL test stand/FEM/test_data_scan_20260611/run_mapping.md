# Run mapping — MPL stand scrappy modal test, 2026-06-11

Auto-scan (`scripts/mpl_event_scan.py`, `scripts/mpl_event_zoom.py`) reconciled against Andrew's
narrative. fs = 10 kHz all files. Raw data untouched; detection used a 5 Hz zero-phase high-pass
(excludes the Dewesoft mandatory-HPF low-frequency relic). Event times below are the detection
times; raw peak may sit up to ~0.3 s later.

KNOWN DETECTOR ARTIFACTS (ignore in inventory.md): (1) "impacts" listed inside acoustic segments
are pink-noise threshold crossings, not taps; (2) "saturation" flags on the pull-release decay
files are false positives (a slowly decaying sinusoid looks flat-topped to the heuristic);
(3) first-pass event counts on tap files used a 2%-of-max floor — the low-threshold second pass
(`second_pass.md`) is authoritative.

## Setup 1 — accel @ TOP-CENTER interface (uncoupled) — `unloaded top.csv` (114 s)
Gap-clustering gives EXACTLY 5 groups x 3 taps = matches narrative:
| group | taps (s, peak m/s²) | Andrew's location | status |
|---|---|---|---|
| 1 | 11.4 (662), 20.4 (627), 24.6 (916) | drive point (top middle) | tap 3 @ 24.6 s = SATURATED per Andrew; data shows cluster 793-916 m/s² (~81-93 g) near a ~100 g rail — DROP IT |
| 2 | 42.2 (30), 46.4 (12), 50.9 (29) | engine-mount cross beam | ok |
| 3 | 61.9 (30), 66.4 (10), 70.5 (83) | middle of shield | ok (amplitude varies) |
| 4 | 82.9 (113), 86.6 (137), 91.7 (65) | top-left corner | ok |
| 5 | 102.9 (31), 106.0 (38), 109.2 (44) | front-left foot | ok |
`acoustic unloaded top.csv`: pink noise 14-76 s (62 s usable), median RMS 0.148 m/s². GOOD.

## Setup 2 — accel @ SHIELD MIDDLE (uncoupled) — `shield tap.csv` (87 s)
Narrative lists SIX locations (top middle, shield same side, shield other side, steel beam,
engine cross beam, top-left corner) but the data contains only FIVE groups of 3:
| group | taps (s, peak m/s²) |
|---|---|
| 1 | 9.1 (64), 12.8 (74), 16.4 (112) |
| 2 | 24.2 (77), 27.6 (73), 31.0 (121) |
| 3 | 39.4 (15), 41.7 (155), 45.8 (190) |
| 4 | 54.7 (20), 57.5 (20), 62.0 (9) |
| 5 | 74.3 (146), 77.6 (82), 81.4 (84) |
No events 62-74 s even at a 1 m/s² floor. **OPEN QUESTION Q1: which of the six named locations
maps to which group — and which location is missing (skipped, or merged with another)?**
`shield acoustic.csv`: pink noise 11-71 s (60 s usable), median RMS 0.140 m/s². GOOD.

## Setup 3 — accel @ TOP-LEFT steel beam (uncoupled) — `top left beam tap.csv` (96 s)
| group | taps (s, peak m/s²) | Andrew's location | status |
|---|---|---|---|
| 1 | 9.5 (23), 12.9 (23), 16.7 (24) | center-top interface | ok |
| 2 | 23.3 (9), 25.6 (95), 28.8 (23) | shield middle | ok |
| 3 | 34.3 (40), 37.2 (29), 40.6 (54) | engine cross beam | ok |
| 4 | 47.1 (258), 61.4 (4), 74.4 (11), 80.8 (94), 87.4 (136) | drive point | 5 candidates — Andrew says drop the saturated one AND the next. Likely drop 47.1 s (biggest) + 61.4 s (tiny, looks muffed). **OPEN QUESTION Q2: confirm which two to drop** |
`top left beam acoustic.csv`: pink noise 12-47 s (35 s), median RMS 0.046 m/s² (stiff location,
weakest acoustic response of the three — still usable).

## Setup 4 — QOI points (uncoupled, accel @ each point) — taps @ center engine beam + acoustic
| file | taps (s, peak m/s²) | acoustic |
|---|---|---|
| `top right avi foot tap and acoustic.csv` | 4.8 (9), 8.7 (21), 13.0 (41) | 19-64 s (45 s), RMS 0.139 |
| `top left avi foot tap and acoustic.csv` | 4.8 (24), 8.3 (22), 13.4 (42) | 19-72 s (53 s), RMS 0.163 |
| `valve tap (engine mount) and acoustic.csv` | 8.8 (8), 12.4 (13), 16.6 (16) | 29-80 s (51 s), RMS 0.019 — much weaker; valve sits on compliant mounting, check SNR before relying on it |
Matches narrative (3 taps each + acoustic). These are the HELD-OUT QOI records.

## Setup 5 — SOLO RULER, 12-inch span, Jorgensen clamp on Tormach 770 mill (rigid base)
| file | events | result |
|---|---|---|
| `solo beam 12 inch span.csv` | ONE pull-and-release, decay ~5.8-21 s | f1 = 3.25 Hz (+ 6.5 Hz harmonic = large-amplitude distortion), f2 = 28.0 Hz |
| `solo beam 12 inch span (repeatability).csv` | ONE pull-and-release, decay ~6.5-13 s | f1 = 3.25 Hz, f2 = 28.0 Hz — re-clamp repeatability EXCELLENT (within Welch resolution 0.25 Hz) |

## Setup 6 — COUPLED: ruler on shield top-center
| file | events | result |
|---|---|---|
| `center beam pull.csv` | ONE long pull-release decay ~4-26 s | f1 = 3.0 Hz (vs 3.25 solo = -7.7% = the coupled/7004C shift), f2 = 27.8 Hz; harmonic comb at 3 Hz spacing = large-amplitude nonlinearity |
| `center beam tappers.csv` | 12 taps in 4 groups: interface 8.6 (78), 26.1 (111), 39.3 (85) — long ruler ring after each (the 8-16/25-32/39-45 s "segments"); then 50.2 (2), 55.8 (3), 61.7 (14) ; 70.5 (9), 76.6 (12), 81.9 (10) ; 89.3 (19), 94.3 (27), 99.8 (22) | interface-tap ring spectrum: 3.0 / 28.5 / 70.8 Hz. **OPEN QUESTION Q3: confirm group->location map (shield = 50.2/55.8/61.7? engine = 70.5/76.6/81.9? top-left = 89.3/94.3/99.8?) and WHERE the accel was for pull + tappers (ruler tip?)** |
| `center beam IF above clamp pull attempt 2.csv` | NO events; featureless broadband noise, 1/f PSD, no structural peaks | LOOKS LIKE THE DEAD/DAMAGED CHANNEL. **OPEN QUESTION Q4: is this when the cable broke? Treat as UNUSABLE unless Andrew says otherwise** |

## Headline physics already visible (preliminary, single-axis, no force — frequencies only)
- Solo ruler (rigid base): f1 = 3.25 Hz, f2 = 28.0 Hz; re-clamp repeatable.
- Coupled (shield base): f1 = 3.00 Hz (-7.7%), f2 = 27.8 Hz (-0.7%); interface ring adds 28.5 +
  70.8 Hz content. The coupled-vs-uncoupled frequency shift IS resolved = the 7004C observable.
- All three uncoupled-stand accel positions have clean 3-tap groups + >=35 s pink-noise records.

## ANSWERS (Andrew, 2026-06-11) — all questions RESOLVED
- A1: "steel beam" and "engine beam" are THE SAME location → 5 locations, 5 groups, mapping in
  narrative order: g1 = top middle (interface), g2 = shield same side as accel, g3 = shield from
  other side, g4 = steel/engine cross beam, g5 = top-left corner.
- A2: drop the saturated drive hit AND the one after it → drop 47.1 s + 61.4 s;
  KEEP 74.4, 80.8, 87.4 s as the 3 good top-left-beam drive-point hits.
- A3: tappers group->location map CONFIRMED (interface 8.6/26.1/39.3; shield 50.2/55.8/61.7;
  engine 70.5/76.6/81.9; top-left 89.3/94.3/99.8). Accel was ON TOP OF THE RULER ("the beam")
  for the coupled pull + tappers. FLAG: potential anomalies — the 22.4 g accel+magnet rides a
  43.9 g ruler (heavy mass loading), every stand tap is measured THROUGH the ruler path, and the
  3 Hz ruler mode dominates the tip response. Treat coupled-tapper stand-mode amplitudes with
  suspicion; ruler-mode frequency content is the trustworthy part.
- A4: `center beam IF above clamp pull attempt 2.csv` = bad data (broken cable) — DELETED at
  Andrew's direction 2026-06-11. Scan records in inventory.md/events.json retained for
  traceability and marked invalid.
- A5: accel axis = OUT-OF-PLANE OF SHIELD direction in EVERY test (all setups, incl. ruler).
- A6: sensor = MMF KS78C, 100 mV/g, +-100 g range → rail ≈ 981 m/s²; the 916 m/s² cluster on the
  dropped drive hit sits right at that rail. Saturation threshold confirmed.
- A7: speaker position/volume held fixed across ALL acoustic runs → cross-file transmissibility
  (valve / avi feet vs reference) is VALID as the held-out QOI.
