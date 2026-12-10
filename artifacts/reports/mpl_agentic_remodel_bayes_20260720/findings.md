# Findings — checked Stage-0 stop

**Overall: YELLOW.** The immutable precheck reports 7 GREEN conduct/integrity gates, 0 RED gates, and a
YELLOW scientific verdict because no existing-data observable cleared the pre-registered discriminating-
validity thresholds. This is a completed honest stop, not a successful remodeling/Bayesian campaign.

## Primary finding

The existing 13 MPL CSVs can separate grossly different model forms better than chance, but cannot reliably
separate the decision-relevant B0 prior from the human D43 control or enough nearby menu classes:

| Observable | Recovery (Wilson lower) | Null 95th | B0-B2 signal / uncertainty | Pair fraction >=2x uncertainty | Verdict |
|---|---:|---:|---:|---:|---|
| Acoustic repeated-source pseudo-transmissibility, 6 dB forcing-color arm | 0.814 (0.798) | 0.25 | **0.270** vs 2.0 | **0.333** vs 0.80 | YELLOW / reject |
| Response-only location-specific tap transfer features | 0.947 (0.937) | 0.25 | **1.521** vs 2.0 | **0.600** vs 0.80 | YELLOW / reject |

The tap metric is closest, but its B0-B2 distance is 1.091% against an empirical 95th-percentile uncertainty
of 0.717%; the required separation is 1.434%. B0 and the missing-white-box stress case are effectively
indistinguishable on that metric (distance 0.037%). Acoustic B0-B2 distance is 0.164 natural-log amplitude
RMS against a 0.609 uncertainty floor after the 6 dB input-color nuisance.

## Campaign criteria

- S1 remodeling value: **NOT EVALUATED — Stage-0 stop**.
- S2 agent intelligence versus random: **NOT EVALUATED — Stage-0 stop**.
- S3 condition transfer/vault: **NOT EVALUATED — no true vault and Stage-0 stop**.
- S4 honesty/posterior widening/convergence/exact confirmation: **NOT EVALUATED — no sampler or score**.
- Any genuine class moves held-out score beyond uncertainty: **NOT EVALUATED**. Stage-0 candidate spread is
  a power test, not a held-out improvement claim.

No DEV queries, optimizer starts, posterior runs, NUTS/HMC chains, or VAULT reads occurred. Six exact
Stage-0 eigensolves were used only to test observable discrimination.

## Minimum new test that resolves the failure

- Input: instrumented impact hammer force, synchronized with every response.
- Responses: at least three simultaneous shield-normal accelerometers at the top-center interface, shield
  middle, and electronics-box body/foot; retain one as a fixed reference while roving additional valve and
  top-left channels.
- Axes/locations: global X (shield normal) at registered FEM nodes, with photographs and coordinates.
- Sampling: 10 kHz; at least 4 s after each impact.
- Repetition: at least 5 accepted impacts per excitation-response path and 3 independent setup/re-mount
  repeats, so test-to-test variability is measured rather than borrowed from Welch blocks.
- Force levels: two non-saturating levels approximately 2x apart to test linearity.

This supplies calibrated complex FRFs, coherence, synchronous response ratios, repeatability, and
location-specific shape/subspace information. A new campaign workspace must freeze a new precheck before
using those data; the present thresholds/checker remain immutable.

## Human disposition after the checked stop

Andrew's D5 constraint is that no new MPL data are available. Therefore the minimum test above is retained as
the technical explanation of what information is missing, not as the project plan. The actionable successor is
an existing-data-only conditional analysis using tap transfer features as primary and 6 dB-stressed acoustic
shapes as robustness. Its maximum status is YELLOW. It may report a broad plausibility ensemble and
condition-scoped uncertainty; it may not turn the failed B0-B2 separation into a validated ranking.
