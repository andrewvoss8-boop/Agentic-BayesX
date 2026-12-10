# Stage-0 quantity contracts

## Q1 — modeled transfer accelerance used only as a feature map

- Symbol: H_BA(f).
- Numerator: shield-normal response acceleration at B [m/s^2].
- Denominator: point force at A [N].
- Coordinate: global X, out of plane of the shield.
- Excitation/response: each registered wrench-tap location and accelerometer location.
- Boundary/hardware: feet fixed for B0/B2 and all candidates except the explicit compliant-foot validity
  perturbation; mounted items per candidate spec.
- Units/scale: modeled (m/s^2)/N on a linear magnitude scale. Test amplitude is not calibrated because force
  was not measured; only the modeled peak set is compared with response-only measured peaks.
- Limits: accelerance tends toward zero as f tends to zero for a fixed elastic structure. Resonances raise
  magnitude and antiresonances suppress it; observed peaks may differ from natural frequencies because modal
  participation, forcing location, damping, and zeros matter.
- Grid/processing: 0.4 Hz modeled grid, 5-90 Hz admission band, zeta=3%; measured 2.5 s maximum Hann tap
  windows, mean detrend, no overlap, registered-hit average.
- Validity: peak/cluster features only; no absolute amplitude, phase, force, coherence, or natural-frequency
  label. Reference is the frozen MPL rebuild quantity convention; standard calibrated modal-test claims are
  explicitly out of scope.

## Q2 — repeated-source acoustic pseudo-transmissibility shape

- Symbol: P_B(f) after within-record log centering.
- Numerator/denominator: response amplitude spectrum at B divided by its own geometric-mean amplitude over
  5-90 Hz. This removes one scalar gain; it is not a simultaneous response ratio.
- Coordinate/excitation: shield-normal response; sequential fixed-position/volume pink-noise speaker.
- Boundary/hardware: feet-fixed stand and registered mounted hardware.
- Units/scale: dimensionless natural-log amplitude diagnostic; plotted decision ratios are linear.
- Limits/resonance: peaks reflect the product of unknown speaker/room forcing and structural transfer. Scalar
  input level cancels by construction; frequency-dependent source drift does not and is represented by the
  6 dB smooth nuisance arm. Low/high-frequency structural limits cannot be isolated without input.
- Grid/processing: 8 s Hann Welch, 50% overlap, constant detrend, 0.125 Hz, 5-90 Hz. Modeled counterpart uses
  uniform in-phase shield pressure and a pink 1/sqrt(f) input shape.
- Validity: repeated-source pseudo-transmissibility only; no calibrated FRF, simultaneous transmissibility,
  phase, apparent mass, or universal acoustic-load claim.

## Q3 — symmetric transfer-feature distance

- Symbol: d(A,B).
- Numerator: nearest-feature absolute frequency difference |f_a-f_b| [Hz].
- Denominator: source feature frequency f_a [Hz], evaluated in both A-to-B and B-to-A directions.
- Units/scale: percent relative frequency, linear; each directional error capped at 10%, then directions and
  complete physical response families receive equal weight.
- Expected behavior: 0% for identical feature sets; 10% for empty/non-empty sets or contrasts beyond the cap.
- Validity: a normalized diagnostic, not an engineering QOI. The denominator makes low-frequency errors count
  more strongly; the symmetric direction penalizes missed and extra features.

## Q4 — Stage-0 decision ratios

- Balanced recovery: correctly classified synthetic candidate observations / all candidate observations,
  dimensionless [0,1]; compared with chance-null 95th percentile.
- B0-B2 signal/uncertainty: candidate feature distance / empirical 95th-percentile observable uncertainty,
  dimensionless; >=2 required.
- Menu-pair fraction: number of 15 pair distances >=2x uncertainty / 15, dimensionless; >=0.80 required.
- These are linear diagnostic axes, so the project frequency-axis log rule is not applicable to the summary
  figure. They support only the proceed/stop decision.
