# Stage-0 data and observable admissibility contract

Frozen before the first new validity metric. Run ID: `mpl_agentic_remodel_bayes_20260720`.

## Engineering decision and scope

Stage 0 decides whether the existing 13 single-axis MPL records support a locked held-out comparison of
genuine model classes. It does not select a winning model. The strongest legal class that clears all
quality, discriminating-power, and chance/null gates is admitted. If none clears, the campaign stops YELLOW
and requests the minimum additional test; likelihood flexibility may not rescue a failed observable.

All records contain time in seconds and one shield-normal acceleration channel in m/s^2 sampled at 10 kHz.
The MMF KS78C accelerometer is nominally 100 mV/g and +/-100 g. No force, speaker voltage, tachometer, or
second response channel was recorded. Separate files do not share a clock or input realization.

## Candidate observable classes

1. **Calibrated FRF / accelerance: rejected by acquisition.** Numerator would be response acceleration
   [m/s^2]; denominator would be synchronous input force [N]. Force is absent in every record. Neither
   absolute amplitude nor phase is legal.
2. **Simultaneous output/output transmissibility: rejected by acquisition.** Each record contains one
   response channel, so no pair shares a realization and clock.
3. **Repeated-source acoustic pseudo-transmissibility: conditionally testable.** The same stationary pink-
   noise speaker location and volume were reported for six sequential response locations. Input does not
   cancel exactly. Each observed and modeled log-amplitude spectrum is centered by its own 5-90 Hz mean,
   eliminating one scalar run gain. Residual smooth frequency-dependent forcing uncertainty is added as a
   nuisance with amplitude standard deviations 1.5, 3, and 6 dB; the 6 dB arm is the admission arm. This
   class can support within-band spectral-shape and transfer-feature claims only, never absolute response,
   apparent mass, calibrated accelerance, or phase.
4. **Response-only transfer-feature sets: conditionally testable.** Wrench-tap peak/cluster features are
   extracted separately for each registered excitation-response path and compared with peaks of the modeled
   transfer accelerance from the same forward model. A measured peak is never called a natural frequency.
   The primary validity band is 5-90 Hz; a 5-35 Hz sparse-band diagnostic is also reported because the prior
   audit found nearest-mode matching uninformative at higher MPL modal density.

## Data-quality calculations

- Tap records: 2.5 s maximum post-onset windows, capped 0.05 s before the next registered event; mean
  detrend; Hann window; no segment overlap; 0.4 Hz nominal resolution; reject a window if |a| exceeds
  883 m/s^2 (90 g) or if fewer than 0.75 s remain. The frozen event map and human-resolved drop decisions
  come from `test_data_scan_20260611/run_mapping.md` and `second_pass.md`.
- Acoustic records: the frozen steady windows from the prior audit; 8 s Hann Welch frames; 50% overlap;
  constant detrend; 0.125 Hz resolution. Frame-to-frame variability measures within-run spectral
  uncertainty, not independent test-to-test variability.
- Clipping: raw maximum plus the registered near-rail rule. The 24.6 s top-center hit is excluded. The
  previously deleted broken-cable file is not among the 13 raw records.
- Usable band: 5-90 Hz for admission. The 90 Hz cap avoids relying on the valve-frame local modes above the
  clean band and keeps the uniform-pressure acoustic approximation in its least-bad regime. Every record is
  still registered even when it is not eligible for the validity likelihood.
- Replication: taps within one file are repeated hits, not independent structure builds. Acoustic Welch
  frames are repeated time blocks of one run. The two solo-ruler records are the only re-clamp repeatability
  pair. Generated/observed data counts and this lack of build/test replication must remain explicit.

## Modeled counterpart and frozen menu

The forward quantity for tap features is shield-normal transfer accelerance

H_BA(w) = -w^2 sum_r phi_r(B) phi_r(A) / (w_r^2 - w^2 + 2 i zeta w_r w),

with mass-normalized modes, response B, excitation A, angular frequency w [rad/s], and fixed Stage-0 modal
damping zeta = 3%. The acoustic counterpart replaces phi_r(A) with the modal force from uniform in-phase
shield pressure and multiplies by a pink 1/sqrt(f) input shape. These are validity comparands, not calibrated
force models.

The six-menu power test is frozen as B0 nominal; B2 at the documented D43 demonstration point; a 0.5x
shield-thickness geometry perturbation (membrane 0.5x, bending 0.125x, mass 0.5x); compliant-foot boundary
representation; white-box removal; and valve-assembly removal. The last four are deliberately distinct
model-form perturbations for validity only, not claims that the confirmed hardware is absent or that the
0.85 mm shield is physically admissible for later search.

## Feature distance, uncertainty, and null

For each excitation-response condition, a peak set is extracted with prominence at least 8% of that
condition's normalized maximum and 1.5 Hz minimum separation. Symmetric capped nearest-feature distance is
the mean of A-to-B and B-to-A nearest relative-frequency errors, each capped at 10%; an empty/non-empty pair
costs 10%. Condition scores are aggregated with equal condition-family weight so many frequency bins or tap
paths do not masquerade as independent tests.

Tap resampling draws registered windows with replacement and re-extracts the averaged feature set. Acoustic
resampling draws Welch frames in contiguous blocks. Synthetic candidate observations use the empirical
feature perturbation/dropout distribution. The chance/null matcher uses random log-uniform feature sets
with the same per-condition feature counts and an independent random candidate label. Seed and Monte Carlo
counts are frozen in `precheck_config.json`.

## Deterministic admission rule

An observable class is GREEN only if all apply:

- its acquisition relation is legal and every used file has a registry row and matching SHA-256;
- at least three complete physical response families contribute;
- all statistics are finite;
- balanced six-class recovery is at least 0.70 and its Wilson 95% lower bound exceeds the null matcher's
  95th-percentile recovery;
- the B0-B2 feature distance is at least twice the empirical 95th-percentile resampling uncertainty;
- at least 80% of the 15 pairwise menu distances are at least twice that uncertainty;
- the result remains GREEN in the class-specific conservative arm: 6 dB smooth forcing-color uncertainty
  for class 3, or the full 5-90 Hz band with observed tap resampling for class 4.

Selection order is calibrated FRF, simultaneous transmissibility, repeated-source pseudo-transmissibility,
then response-only features. A stronger class that is acquisition-illegal is skipped. A conditionally legal
class that misses a discriminating threshold is rejected with its worst-case numbers. If neither class 3 nor
class 4 is GREEN, `out/validity_gate.json` is YELLOW and science stages FREEZE through VAULT are not run.

## References and limits

The conventions follow the frozen MPL rebuild's quantity definition and the general requirements of modal
testing practice (input/output synchronization for FRFs; coherence and calibrated force for absolute
accelerance). No standards-alignment claim is made because the scrappy acquisition lacks a force channel,
simultaneous roving responses, coherence, and independent repeat tests. The Stage-0 test only asks whether
the registered limited-data observable can discriminate this frozen menu within its stated uncertainty.
