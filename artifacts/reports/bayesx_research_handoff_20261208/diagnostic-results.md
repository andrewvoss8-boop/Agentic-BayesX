# What can one ShockSat measurement tell us about another?

Exploratory reanalysis, December 6, 2026. All inputs came from previously examined public development files. The two datasets answer different questions. The June impact caches contain a matrix of measured channels and drives. The November pilot digitizations compare NASA's correlated FEM and NASA's modal test at two driving points. Neither experiment below uses the 262 November deciding curves.

## 1. Hide a whole sensor location

For each target drive, remove every response at one physical location. Predict each missing acceleration magnitude from responses at other locations under that *same* drive. The baseline takes the median of all remaining channels on the same structural axis at each frequency. The local predictor takes the median of the three closest channels on that axis by Euclidean distance in inches. This simple rule knows the sensor map but has no FEM and no information about load paths across joints. Repeated ties use the cached channel order.

We used all 84 cached channels at 35 distinct positions and all 57 frequency bins. For each rule, take median absolute dB error over bins, then the median over held-out axes at each location, then the median across locations. Each site counts once. The magnitude ratio uses 20 log₁₀. These are point-prediction errors against the archived measurements.

| Target drive | Hits in this cache | All other same-axis channels | Three nearest same-axis channels | Change in error |
|---|---:|---:|---:|---:|
| 990X | 1 | 4.40 dB | 5.62 dB | +1.22 dB |
| 990Y | 4 | 5.31 dB | 3.64 dB | −1.67 dB |
| 990Z | 4 | 5.01 dB | 4.38 dB | −0.63 dB |
| 900Z | 4 | 5.05 dB | 3.71 dB | −1.34 dB |

**Interpretation.** There is useful local amplitude information in three cached drives under dense instrumentation. That gives the FEM an inexpensive comparator. The weakest result is the single-hit cache. Hit count, input direction, force quality and test conditions co-vary here. Attributing the difference to any one of them requires another experiment. A whole *panel* with sparse instruments is a harder problem. This result measures typical magnitude error and gives no assurance about peak underprediction, phase or derived loads.

**Why this comparison survives one important calibration uncertainty.** At a given frequency all the responses under one drive share the force denominator. Multiplying every channel by the same finite factor adds the same dB offset to the target and both same-drive predictors, leaving their errors unchanged. The broadband source-channel correction also subtracts a same-drive median. That cancellation protects these relative comparisons from a common gain. A bad trigger, inadequate input, channel swap, sensor-specific gain or unrelated noise can still change which locations look similar. Absolute loads require calibrated force and response.

**What if that same location has been measured under a different drive?** Starting from the same all-other, axis-matched reference, estimate whether this channel usually reads high or low from its reading under one other drive. Compute the median over frequency of its dB difference from the *other* same-axis sites under the source drive. Add just that offset to the reference at the target drive. Median site error decreased in all 12 ordered comparisons, by 0.05–1.27 dB (rounded). These 12 reuse four drives on one article. A persistent offset could reflect structural participation, mounting, electronics or noise. A sensor swap or a calibrated independent instrument would help distinguish them. [Per-drive scores](channel-transfer/site-scores.csv)

**How much detail should be transferred?** A separate, channel-weighted calculation hid one channel under one drive and used all 83 other target channels as its reference. Other axes at its physical site could remain visible. A source-channel broadband offset improved median channel error in 9 of 12 directions. Transferring its entire frequency-by-frequency offset improved it in 5 of 12 directions. The stronger site-masked, axis-matched test above followed this initial calculation. The two summaries weight channels and sites differently. [Pair scores](channel-transfer/scores.csv)

## 2. Carry a FEM gain correction from one driving point to the other

For each of NASA's two previously digitized modal-survey plots, calculate the signed residual at each visible plot column as 20 times the difference between the test and FEM log₁₀ magnitudes. Fit a *single* dB offset on one plot by taking the median residual, which minimizes mean absolute error there. Add that offset to the NASA FEM at the other driving point. The primary exploratory band was 45–200 Hz. Score mean absolute error in dB across columns with both traces visible and unflagged. This uses raw digitized columns. The November confirmatory protocol has its own smoothing, score and exclusions.

| Fit on | Test on | Fitted offset | Unadjusted error | Transferred error |
|---|---|---:|---:|---:|
| 11101 X | 11110 Y | +0.29 dB | 6.71 dB | 6.87 dB |
| 11110 Y | 11101 X | −2.79 dB | 7.06 dB | 7.68 dB |

Including every finite column makes the X-derived offset zero and the Y-derived offset −2.78 dB. The latter still worsens the X error (6.62 to 7.37 dB). Below 150 Hz, the X-derived offset *helps* Y (4.38 to 3.88 dB) while the reverse direction worsens. The result depends on bandwidth, driving point and digitizer treatment. Hundreds of adjacent plot columns are two curves on one article. The small changes do not justify a significance claim. A shared calibration gain is a poor *complete* explanation here. This says little about physically constrained mode-shape updating or coherent interface loads. [All six settings](drive-transfer/results.jsonl)

## Reproduction and evidence checks

From this workspace, run the following with Python 3.10+ and NumPy. The last command needs only the Python standard library.

```sh
python3 channel-transfer/analyze.py
python3 channel-transfer/sites.py
python3 drive-transfer/analyze.py
```

Both experiments are deterministic. Channel IDs and frequency arrays match exactly across the four files. A constructed case with identical channel patterns and a known change in overall level produced zero transfer error with both implementations that use prior site measurements. The seven input files were matched to Git blob hashes from public commit 3cf9db1. The manifests include SHA-256 values. [Impact cache provenance](channel-transfer/provenance.json) · [Driving-point provenance](drive-transfer/provenance.json) · [June methods and coherence by drive](https://github.com/andrewvoss8-boop/Agentic-BayesX/blob/3cf9db18b9abf7bdd2ba78095afb6585a84b7289/artifacts/reports/shocksat_multiref_amplitude_20260622/packet.md)

**Acquisition caveat.** These are comparisons on exported caches. Their FFT grid implies 250 kS/s, matching the June code's constant. The accompanying instrumentation table lists 100 kS/s. For Test07 specifically, the archived June parser recorded a 4-microsecond sample interval from MAT headers, supporting 250 kS/s for the inspected channels. The June loader also selects positive structural-axis strings and reads recorder indices directly. Its mapped channels are a subset of the instrumentation. The calculations above use identical grid indices on each cache and retain the upstream labels. Until per-record timebase, channel/force identity and gain are verified, use these as cache diagnostics and avoid assigning the outcome to a physical mode. [June loader](https://github.com/andrewvoss8-boop/Agentic-BayesX/blob/3cf9db18b9abf7bdd2ba78095afb6585a84b7289/artifacts/reports/shocksat_multiref_amplitude_20260622/code/realfrf.py)

The follow-up timing check resolves the most important caveat for 990X. NASA's own Test07 plot places the hit near 0.500 s. The short cache stops at 0.273 s. Exclude comparisons involving that cache from physical conclusions. Of the other drives, 990Y has the strongest existing evidence for valid excitation. Its three-neighbor estimate reduced median site error from 5.31 to 3.64 dB. The Z-drive scores remain provisional pending per-hit checks. [Original plots and acquisition audit](notes/measurement-audit.md)
