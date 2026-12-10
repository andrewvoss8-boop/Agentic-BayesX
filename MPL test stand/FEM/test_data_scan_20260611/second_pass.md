# Second-pass checks (scripts/mpl_event_zoom.py, 2026-06-11)

## 1. Clip check (raw data, +-25 ms around each big hit)
- unloaded top.csv @ 11.4s: peak 662 m/s², max consecutive near-extreme = 1, top-band samples 1 (1 distinct) -> **ok**
- unloaded top.csv @ 20.4s: peak 98 m/s², max consecutive near-extreme = 1, top-band samples 1 (1 distinct) -> **ok**
- unloaded top.csv @ 24.6s: peak 0 m/s², max consecutive near-extreme = 1, top-band samples 2 (2 distinct) -> **ok**
- top left beam tap.csv @ 47.1s: peak 260 m/s², max consecutive near-extreme = 1, top-band samples 1 (1 distinct) -> **ok**
- top left beam tap.csv @ 74.4s: peak 3 m/s², max consecutive near-extreme = 1, top-band samples 1 (1 distinct) -> **ok**
- top left beam tap.csv @ 80.8s: peak 7 m/s², max consecutive near-extreme = 1, top-band samples 1 (1 distinct) -> **ok**
- top left beam tap.csv @ 87.4s: peak 14 m/s², max consecutive near-extreme = 1, top-band samples 1 (1 distinct) -> **ok**
- figure: `figures/clip_check_zooms.png`

## 2. Low-threshold re-detection (fixed per-file floors; impacts only, 0.6 s min separation; events inside acoustic segments not re-listed)
- **unloaded top.csv** floor 4.0 m/s²: 19 events in 13 groups (t(peak m/s²)): [11.4(663), 12.0(9)]; [20.4(627), 21.0(12)]; [24.6(596), 25.5(9)]; [42.2(30)]; [46.4(12)]; [50.9(29)]; [61.9(30)]; [66.4(10)]; [70.5(83)]; [82.9(113)]; [86.6(137), 87.2(4)]; [91.7(65)]; [102.9(31), 106.0(38), 109.2(44)]
- **shield tap.csv** floor 1.0 m/s²: 15 events in 10 groups (t(peak m/s²)): [9.1(64)]; [12.8(74)]; [16.4(112)]; [24.2(77), 27.6(73), 31.0(121)]; [39.4(15), 41.7(155)]; [45.8(190)]; [54.7(20), 57.5(20)]; [62.0(9)]; [74.3(146), 77.6(82)]; [81.4(84)]
- **top left beam tap.csv** floor 2.0 m/s²: 14 events in 9 groups (t(peak m/s²)): [9.5(23), 12.9(23)]; [16.7(24)]; [23.3(9), 25.6(95), 28.8(23)]; [34.3(40), 37.2(29), 40.6(54)]; [47.1(258)]; [61.4(4)]; [74.4(11)]; [80.8(94)]; [87.4(136)]
- **center beam tappers.csv** floor 1.0 m/s²: 16 events in 12 groups (t(peak m/s²)): [8.6(78), 9.3(5), 9.9(2)]; [26.1(111), 26.7(2)]; [39.3(85), 39.9(2)]; [50.2(2)]; [55.8(3)]; [61.7(14)]; [70.5(9)]; [76.6(12)]; [81.9(10)]; [89.3(19)]; [94.3(27)]; [99.8(22)]
- **valve tap (engine mount) and acoustic.csv** floor 0.5 m/s²: 3 events in 3 groups (t(peak m/s²)): [8.8(8)]; [12.4(13)]; [16.6(16)]
- **top left avi foot tap and acoustic.csv** floor 0.5 m/s²: 69 events in 3 groups (t(peak m/s²)): [4.8(24), 8.3(22)]; [13.4(42)]; [19.6(1), 20.7(1), 21.6(1), 22.3(1), 23.4(1), 24.1(1), 24.8(1), 25.5(1), 26.4(1), 27.3(1), 28.5(1), 29.1(1), 29.7(1), 30.8(1), 31.7(1), 32.4(1), 33.5(1), 34.3(1), 35.0(1), 35.6(1), 36.5(1), 37.5(1), 38.6(1), 39.2(1), 39.8(1), 40.5(1), 41.2(1), 41.8(1), 42.5(1), 43.3(1), 44.1(1), 44.8(1), 45.7(1), 46.6(1), 47.5(1), 48.1(1), 48.7(1), 49.3(1), 49.9(1), 51.0(1), 51.9(1), 52.6(1), 53.7(1), 54.5(1), 55.2(1), 55.9(1), 56.7(1), 57.6(1), 58.2(1), 58.8(1), 59.4(1), 60.1(1), 60.7(1), 61.4(1), 62.0(1), 62.7(1), 63.5(1), 64.3(1), 65.0(1), 65.7(1), 66.8(1), 67.6(1), 68.3(1), 68.9(1), 70.2(1), 71.2(1)]
- **top right avi foot tap and acoustic.csv** floor 0.5 m/s²: 46 events in 4 groups (t(peak m/s²)): [4.8(9)]; [8.7(21)]; [13.0(41)]; [20.1(1), 21.5(1), 22.9(1), 23.6(1), 24.8(1), 26.1(1), 26.9(1), 27.9(1), 28.9(1), 30.2(1), 31.6(1), 32.5(1), 33.4(1), 34.1(1), 34.9(1), 36.7(1), 37.4(1), 38.0(1), 39.0(1), 39.6(1), 40.3(1), 41.7(1), 43.5(1), 45.0(1), 46.3(1), 47.1(1), 48.1(1), 49.1(1), 49.7(1), 50.4(1), 51.8(1), 53.2(1), 53.9(1), 55.2(1), 56.4(1), 57.2(1), 58.2(1), 59.0(1), 59.8(1), 60.5(1), 61.9(1), 63.3(1), 64.0(1)]

## 3. Ruler / coupled ring spectra (Welch on the stated decay window, HP 2 Hz)
- solo beam 12 inch span.csv [7.0-20.0s]: dominant 3.25 Hz; top peaks: 3.2, 6.5, 28.0
- solo beam 12 inch span (repeatability).csv [7.5-13.0s]: dominant 3.25 Hz; top peaks: 3.2, 28.0, 6.5
- center beam pull.csv [5.0-16.0s]: dominant 3.00 Hz; top peaks: 3.0, 27.8, 6.2
- center beam IF above clamp pull attempt 2.csv [2.0-28.0s]: dominant nan Hz; top peaks: 
- center beam tappers.csv [9.0-15.0s]: dominant 28.50 Hz; top peaks: 28.5, 3.0, 70.8
- figure: `figures/ruler_ring_spectra.png`