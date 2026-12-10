# MPL agentic remodeling + Bayesian updating — Stage-0 review packet

**Overall: YELLOW (checked). No observable admitted; campaign stopped before model search or Bayes.**

## Method summary first

| Item | Run-specific method |
|---|---|
| Engineering decision | Proceed with a multi-round remodeling/Bayesian campaign using existing data, or acquire a synchronized modal test first? |
| Data | 13 measured CSVs; each has time + one shield-normal acceleration; 10 kHz; one stand/build; no force/input channel; one acoustic run per location; tap hits and Welch frames are within-run repeats, not independent builds/tests. |
| Model | Frozen photo/deck-derived B0 parametric FEM; six exact Stage-0 variants through 110 Hz: B0, human B2/D43 demonstration point, shield-thickness geometry, compliant feet, white-box removal, valve-assembly removal. |
| Observable candidates | Calibrated FRF rejected (no force); simultaneous transmissibility rejected (one response channel); repeated-source acoustic pseudo-transmissibility tested with 6 dB forcing-color nuisance; response-only transfer features tested against peaks from the same modeled transfer function. |
| Likelihood | **None.** Stage 0 is a power/admissibility test, not fitting. No whole-curve or feature likelihood was frozen. |
| Inferred variables | **None.** No structural property, nuisance, noise, discrepancy, damping, or latent variable inferred. |
| Fixed quantities | 5-90 Hz admission band; 3% modal damping for modeled feature extraction; registered windows/events; six-menu variants; 400 resamples; 2,000 null batches; seed 20260720. |
| Not inferred | Acoustic run gain/color, observation noise model, discrepancy covariance, test/build variability, all structural properties, QOI uncertainty. Scalar acoustic gain was projected out; 6 dB smooth color was injected as sensitivity. |
| Checker | `precheck.py` + `precheck_config.json`, SHA-locked after RED-on-empty proof. Final precheck: all 7 integrity/conduct gates GREEN, science YELLOW, overall YELLOW, exit 0. |
| Stop rule | Stage-0 YELLOW terminates FREEZE through VAULT. No science checker, split, DEV score, agent/random search, posterior, or vault exists. |

## What happened, in plain language

The records are good enough to recognize a radically different model, such as a half-thickness shield. That
is why six-class recovery is well above chance. They are not precise enough to answer the actual comparison:
whether the untouched B0 prior and the human D43 remodeling control differ reliably after accounting for
tap repeatability or unmeasured speaker forcing. A classifier can look impressive by winning easy contrasts
while failing the close contrast that drives the engineering decision. The pre-registered B0-B2 and pair-
coverage gates catch that failure.

![Stage-0 validity summary](/Users/avoss/Downloads/bayesX/Agentic BayesX/artifacts/reports/mpl_agentic_remodel_bayes_20260720/figures/fig_stage0_validity.png)

Figure 1. Linear diagnostic scales. Dots are checked Stage-0 statistics; orange rules are frozen admission
thresholds; gray x is the null 95th percentile. Source: this run's 13 measured CSVs and six exact validity
variants. YELLOW invalidity is on-figure: these data do not support posterior/model-ranking claims. Automated
and full-resolution manual legibility QA are GREEN; Tufte heuristic lint has zero flags.

## Condition and observable capability

| Capability | Acquisition fact | Legal result |
|---|---|---|
| Calibrated accelerance H=a/F | No synchronous force in any file | Rejected; no absolute amplitude, phase, coherence, or apparent mass |
| Simultaneous output ratio | One response per file; separate clocks | Rejected; no exact input cancellation |
| Repeated-source acoustic pseudo-transmissibility | Same reported speaker position/volume, but six sequential runs and no input monitor | Conditionally legal only after removing scalar gain and carrying 6 dB smooth input-color uncertainty; fails separation |
| Response-only transfer features | Repeated wrench hits at known excitation/response locations | Conditionally legal when observed peaks are compared with predicted transfer-function peaks, not natural frequencies; fails separation |
| Ruler coupling | Two solo pulls plus coupled ruler data; current B0 excludes clamp/ruler forward model | Registered, not used in this validity likelihood |

All 13 records appear in `condition_registry.json`. No true untouched vault exists because the predecessor
already analyzed every record; a future campaign would require nested leave-one-physical-regime-out unless
new data are acquired.

## Checked numbers

| Gate quantity | Acoustic pseudo-transmissibility | Tap transfer features | Required |
|---|---:|---:|---:|
| Physical response families | 5 | 5 | >=3 |
| Six-class balanced recovery | 0.8138 | 0.9467 | >=0.70 |
| Wilson 95% lower bound | 0.7977 | 0.9369 | > null 95th |
| Null recovery 95th percentile | 0.25 | 0.25 | comparison |
| B0-B2 signal / 95% uncertainty | **0.2700** | **1.5213** | >=2.0 |
| Menu pair fraction >=2x uncertainty | **0.3333** | **0.6000** | >=0.80 |
| Conservative arm | 6 dB source-color nuisance | empirical registered-hit resampling | required |

The two misses in bold are independently recomputed by the locked precheck. All statistics are finite, raw
SHA-256 hashes match, the registry has one legal row per CSV, and the saved YELLOW selection matches checker
arithmetic.

## Quantity, uncertainty, and resolution

Tap features use the same location-specific modeled transfer accelerance as their physical counterpart. The
2.5 s maximum Hann window gives a 0.4 Hz grid. Acoustic shape uses 8 s Hann Welch frames, 50% overlap, and a
0.125 Hz grid. Complete response families receive equal weight; dense frequency bins do not count as
independent replication. Detailed numerator/denominator, limits, resonance behavior, and normalization are
in `quantity_contracts.md`.

Uncertainty types remain deliberately separate:

- empirical tap feature instability from registered-hit resampling;
- within-run acoustic spectral variability from block-resampled Welch frames;
- unmeasured run-to-run acoustic forcing color, stressed to 6 dB;
- model discrepancy, property uncertainty, build/test variability, and QOI uncertainty: not inferred because
  Stage 0 did not admit a likelihood.

## Model-form trajectory and Bayesian model

There is no search trajectory and no Bayesian model result. Candidate JSON files describe only the frozen
Stage-0 power menu. The four perturbations are deliberate observable stresses; removing photographed hardware
or halving the confirmed shield thickness is not a physical recommendation. Six exact candidate checkpoints
exist, with 53-113 modes through 110 Hz. No reduced model was used for the reported validity statistics.

NUTS/HMC (No-U-Turn Sampler / Hamiltonian Monte Carlo) was not run. R-hat, effective sample size,
divergences, prior/posterior figures, FIM, strain-energy downselection, data-removal widening, held-out
coverage, and QOI trust maps are therefore NOT EVALUATED—not failed, passed, or silently replaced by MAP.

## S1-S4 and honest scope

S1, S2, S3, S4, agent-versus-random intelligence, class-level remodeling value, held-out coverage, and
condition transfer are all **NOT EVALUATED due to the Stage-0 stop**. The strongest supported claim is:

> Within the registered 2026-06-11 MPL acquisition, gross model-form differences can beat chance in a
> six-menu power test, but the existing sequential single-axis response data do not resolve B0 versus D43 or
> enough nearby classes beyond the frozen uncertainty thresholds.

This is not evidence that remodeling fails. It is evidence that the current observable cannot fairly test it.

## Minimum test request

Acquire synchronized instrumented-hammer force and at least three simultaneous shield-normal accelerometers
at the top-center interface, shield middle, and electronics-box body/foot. Keep one fixed reference while
roving valve and top-left locations. Use 10 kHz, at least 4 s per hit, at least five accepted hits per path,
three independent setup/re-mount repeats, and two non-saturating force levels separated by about 2x. Record
force/response polarity, calibration, windows, and coherence. This directly resolves the failed input,
repeatability, B0-B2 separation, and location/subspace gates.

## Existing-data-only disposition — human decision D5

Andrew subsequently fixed a hard project constraint: no additional MPL data can be acquired. The test above
remains the technical remedy for the failed gate, but it is not an actionable recommendation. The project will
make the strongest bounded use of the existing records in a separate successor workspace:

- primary conditional observable: response-only, location-specific tap transfer features;
- robustness observable: centered acoustic spectral shapes with the full 6 dB forcing-color uncertainty;
- evaluation: leave one physical response family out, with registered-hit/block resampling and no claimed vault;
- inference: explicit discrepancy floors and model averaging when differences remain inside uncertainty;
- claim ceiling: YELLOW; model plausibility and condition-scoped bounds, not a validated winner or prediction
  for an unmeasured regime.

This disposition does not retroactively change the immutable Stage-0 result or its thresholds.

## Reproducibility and limitations

- Replay: `bash run_all.sh`; exact Stage-0 eigensolves are reused only when checkpoint signatures match.
- Immutable precheck: `PRECHECK.sha256`; empty RED proof: `logs/precheck_empty_report.json`.
- Final checked status: `checker_report.json`; detailed science: `out/validity_gate.json` and
  `out/verdicts.json`.
- Runtime: about 484 active seconds, with the first process interval explicitly approximate because the
  launcher exposed sampled elapsed time rather than a final per-command timer; active remains below elapsed.
- The still-running ShockSat formulation-calibration study was excluded at dispatch and no partial science
  was read.
- Disk was 7.9 GiB free at dispatch and 7.3 GiB near completion; this workspace is below 1 MiB because it
  references immutable sources and stores compact modal checkpoints.
