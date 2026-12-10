# Extracted features (scripts/mpl_feature_extract.py, 2026-06-11)

## Ruler (pull-release, late-decay fits)
- solo (Tormach mill, rigid): f1 = 3.196 Hz, zeta = 0.31% (fit 8.7-21.0 s, env 5-30% of max) — `solo beam 12 inch span.csv`
- solo re-clamp: f1 = 3.196 Hz, zeta = 0.24% (fit 7.5-14.0 s, env 5-30% of max) — `solo beam 12 inch span (repeatability).csv`
- coupled (shield top-center): f1 = 3.078 Hz, zeta = 0.27% (fit 12.7-36.9 s, env 8-60% of max) — `center beam pull.csv`

## Tap-spectra peak picks (Hz, by accel position / tap location)
### unloaded top.csv — accel @ top-center interface (uncoupled)
- drive point (top middle) (2 taps): [78.44, 147.5, 209.69, 280.0, 371.25, 481.88]
- engine/steel cross beam (3 taps): [78.75, 102.5, 116.88, 207.81, 280.31, 371.56]
- shield middle (3 taps): [78.75, 116.88, 147.81, 207.81, 230.31, 371.25]
- top-left corner (3 taps): [116.56, 147.5, 211.25, 230.0, 280.0, 371.25]
- front-left foot (3 taps): [78.75, 102.5, 117.19, 208.12, 280.31, 377.5]
### shield tap.csv — accel @ shield middle (uncoupled)
- top middle (interface) (3 taps): [10.0, 85.94, 106.25, 165.0, 241.56, 329.06]
- shield same side (3 taps): [125.94, 165.31, 193.44, 241.25, 450.0, 470.31]
- shield other side (3 taps): [10.0, 165.31, 193.75, 241.56, 293.75, 450.62]
- engine/steel cross beam (3 taps): [124.06, 166.25, 169.38, 193.75, 395.62, 452.19]
- top-left corner (3 taps): [65.94, 117.19, 165.0, 193.44, 240.94, 395.31]
### top left beam tap.csv — accel @ top-left steel beam (uncoupled)
- center-top interface (3 taps): [21.25, 119.06, 210.62, 241.56, 286.56, 395.31]
- shield middle (3 taps): [65.62, 165.0, 193.75, 240.94, 395.94, 451.88]
- engine/steel cross beam (3 taps): [65.94, 123.75, 147.19, 165.62, 230.94, 396.56]
- drive point (top-left beam) (3 taps): [21.25, 65.94, 117.19, 147.19, 193.44, 395.62]
### center beam tappers.csv — accel ON RULER TIP (coupled; FLAG: ruler-path filtered)
- interface (above clamp) (3 taps): [19.06, 28.12, 70.31, 272.5, 377.19]
- shield middle (3 taps): [3.12, 28.44, 70.94, 166.25, 241.25, 381.25]
- engine/steel cross beam (3 taps): [3.12, 28.75, 70.94, 150.31, 256.88, 370.62]
- top-left beam (3 taps): [3.12, 21.56, 72.19, 98.75, 256.88, 379.06]
### top right avi foot tap and acoustic.csv — accel @ avi box right foot
- engine/steel cross beam (3 taps): [72.5, 128.12, 208.12, 355.62, 373.12, 446.25]
### top left avi foot tap and acoustic.csv — accel @ avi box left foot
- engine/steel cross beam (3 taps): [25.62, 128.12, 230.94, 256.88, 370.94, 455.94]
### valve tap (engine mount) and acoustic.csv — accel @ valve body
- engine/steel cross beam (3 taps): [11.25, 52.81, 124.06, 214.38, 290.62, 396.56]

## Acoustic
See `figures/acoustic_psd_transmissibility.png`; QOI transmissibilities vs shield reference; ambient floor overlaid.
## Ruler geometry closure (Andrew inputs 2026-06-11: total ~13 in, span 12 in, accel at very tip,
## clamp 417.3 g; ruler 43.9 g + accel/magnet 22.4 g from teaching doc)
Back-calculated from MEASURED solo f1 = 3.196 Hz (rigid Tormach base), cantilever + tip mass:
- rho_L = 0.133 kg/m; m_span = 40.5 g; m_eff = 32.0 g (Rayleigh, 0.2357*m_span + m_tip)
- k_tip = 12.9 N/m ; EI = 0.122 N m^2
- implied section: b = 1.00 in, h = 0.66 mm @ E = 193-200 GPa -> implied ruler mass 44.3-44.8 g
  vs 43.9 g MEASURED = closes within ~1-2%. Mass and frequency agree on the same section:
  the solo ruler model is PINNED (independent checks, no tuning).
- f2/f1 = 8.76 measured (no-tip cantilever 6.27; large tip mass raises it -> consistent).
- Coupled config dead mass on shield top edge = clamp 417.3 + ruler 43.9 + accel 22.4 = 483.6 g
  (must be in the coupled FEM; it is NOT negligible for the local panel).
- NOTE: fable FEM-rebuild ledger recorded clamp = 415.3 g, Andrew chat says 417.3 g. 2 g = 0.5%,
  dynamically immaterial; using 417.3 (latest direct statement). Flagged for the ledger.
