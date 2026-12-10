# Quantity contracts — MPL existing-data-only conditional ensemble

Reuses the predecessor Stage-0 contracts for the observables; adds the generalized-loss and plausibility-weight
quantities used for updating. Every observed peak is compared with the **same-path modeled transfer feature**,
never with an undriven natural-frequency list.

## Q1 — modeled transfer accelerance H_BA(f) used ONLY as a feature map
- Numerator: shield-normal response acceleration at B [m/s^2]. Denominator: point force at A [N].
- Coordinate: global X (out of plane of the shield). Excitation/response: each registered tap and accelerometer
  location; acoustic uses uniform in-phase shield pressure with a pink 1/sqrt(f) input shape.
- Boundary/hardware: feet SPC-fixed for all classes except M1 (compliant-foot boundary representation).
- Scale: modeled (m/s^2)/N, linear magnitude. Test amplitude is NOT calibrated (force unmeasured); only the
  modeled peak SET is compared with response-only measured peaks.
- Limits: accelerance -> 0 as f -> 0 for a fixed elastic structure; resonances raise, antiresonances suppress;
  observed peaks may differ from natural frequencies (participation, forcing location, damping, zeros matter).
- Grid/processing: 0.4 Hz modeled grid, 5–90 Hz admission band, zeta = 3% (repeat 1% / 5%).
- Validity: peak/cluster features only; NO absolute amplitude, phase, force, coherence, or natural-frequency label.

## Q2 — repeated-source acoustic pseudo-transmissibility shape P_B(f)
- Response amplitude spectrum at B divided by its own within-record geometric-mean amplitude over 5–90 Hz
  (removes one scalar gain; NOT a simultaneous response ratio).
- Sequential fixed-position pink-noise speaker; feet-fixed stand + registered hardware.
- Dimensionless natural-log amplitude diagnostic. Frequency-dependent source drift does NOT cancel and is carried
  by the 6 dB smooth forcing-color arm.
- Grid/processing: 8 s Hann Welch, 50% overlap, constant detrend, 0.125 Hz, 5–90 Hz.
- Validity: repeated-source pseudo-transmissibility ONLY; never transmissibility, FRF, phase, or apparent mass.

## Q3 — symmetric transfer-feature distance d(A,B)
- Nearest-feature |f_a - f_b| [Hz] over source feature f_a [Hz], both directions, each capped at 10%, then
  directions and complete physical response families receive EQUAL weight. 0% for identical sets; 10% for
  empty/non-empty contrast. A normalized diagnostic, not an engineering QOI.

## Q4 — training feature loss L_train(theta, M)  [%]
- Equal-response-family mean of Q3 between modeled and observed features over the training fold's paths.
- Lower is better. Dense paths get no extra weight.

## Q5 — discrepancy floor tau_fold  [%]
- tau_fold = max(0.7171801071%, fold_q95), where fold_q95 = 95th-percentile registered-hit bootstrap feature
  distance in the training fold. Hard minimum; the fit may not shrink discrepancy below it.

## Q6 — loss-tempered generalized posterior and plausibility weight (dimensionless)
- p_tau(theta | D_train, M) ∝ p(theta | M) * exp[ -L_train(theta, M)^2 / (2 * tau_fold^2) ].
- This is a loss-tempered generalized posterior, NOT a physical measurement likelihood.
- Model weight = loss-tempered plausibility weight, NOT the posterior probability that the model is true.
  Reported with sensitivity to tau, prior scale, damping, bootstrap seed, and candidate menu.

## Q7 — acoustic centered-shape loss  [ln-amplitude RMS]
- Root-mean-square difference between within-record centered log model and observed shapes, equal-family mean,
  under 1.5 / 3 / 6 dB smooth forcing-color perturbation. Robustness only; cannot rescue a failed tap result.
