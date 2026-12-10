# What one beam assembly tells us about the next

At **20 cN·m bolt torque and 10 mN shaker force**, the Orion beam's sixth-mode resonance moved more between four rebuilds than it did across four retightenings of the same assembly. Both nominal 90% prediction intervals learned from retightening alone covered **2 of 4** rebuilt peak mobilities and **0 of 4** rebuilt peak frequencies. Each observation comes from a separate plotted sweep. The four same-assembly tests included loosening and retightening bolts in different orders. The rebuilt group underwent complete joint disassembly and reassembly. [Teloli thesis, Figures 58–59 and Tables 5–6](https://repositorio.unesp.br/server/api/core/bitstreams/f967032d-472a-4909-8628-6d94b51e3105/content#page=163) · [Measurement protocol](https://doi.org/10.1016/j.dib.2021.107627)

## Matched comparison

![Peak mobility and peak frequency under retightening and full reassembly](rebuild-transfer.png)

| Sixth-mode quantity | Same assembly, four retightenings | Four complete rebuilds |
|---|---:|---:|
| Mean peak mobility in published dB | −13.11 | −12.25 |
| Standard deviation of peak mobility | 0.36 dB | 0.88 dB |
| Mean frequency at the plotted maximum | 1,735.94 Hz | 1,732.13 Hz |
| Standard deviation of frequency at the plotted maximum | 0.80 Hz | 6.12 Hz |

The 2.46-fold increase in amplitude scatter compares sample standard deviations on a log-amplitude scale. The corresponding comparison from the authors' independently tabulated values is 0.87/0.36 = 2.42. The plotted frequency maxima lie on a roughly 1 Hz grid. The authors tabulate frequency standard deviations of 6.11 and 0.91 Hz, respectively. Use the frequency result at that precision.

| Calibration for the rebuilt peak mobility | Targets covered | Mean 90% width | Median absolute point error | Mean interval score |
|---|---:|---:|---:|---:|
| Same assembly, Gaussian plug-in | 2/4 | 1.18 dB | 0.79 dB | 10.69 dB |
| Same assembly, reference Bayesian Student t | 2/4 | 1.88 dB | 0.79 dB | 7.87 dB |
| Three other rebuilds, Gaussian plug-in, leave one out | 2/4 | 2.83 dB | 0.91 dB | 5.00 dB |
| Three other rebuilds, reference Bayesian Student t, leave one out | 4/4 | 5.80 dB | 0.91 dB | 5.80 dB |

Lower interval score is better. The score adds interval width and 20 times any distance outside a 90% interval. Learning from rebuilds improved the score of both methods here. The Bayesian interval with rebuild data spanned every target but cost 5.80 dB in mean width, versus a 5.00 dB mean score for the narrower Gaussian intervals. All inputs for each matched pair of estimators were identical. The reference Bayesian interval has an algebraically identical classical Student t prediction interval. The data therefore support including physical build variation in the workflow. They provide no general preference between Bayesian and classical inference.

## Other recovered conditions

At 80 cN·m, seven complete rebuild sweeps were individually identifiable at each force. The peak-mobility SD was 0.55 dB at 10 mN and 0.21 dB at 250 mN. In leave-one-rebuild-out prediction, the Gaussian and Student t intervals covered 6/7 and 7/7 at low force, and 5/7 and 6/7 at high force. Their mean interval scores were 1.90 and 2.40 dB at low force, then 1.09 and 1.02 dB at high force. Treat the two force settings as repeated conditions on a small experimental campaign. Each fold shares calibration builds with other folds.

## Scope and provenance

The prespecified target was the sampled peak of free-end velocity divided by measured shaker force, reported on the authors' dB scale. The original MATLAB sweeps would allow per-run force-scale and sweep-boundary checks. The public data-file service returned HTTP 403. I found the lead author's doctoral thesis at UNESP and the data article at FEMTO-ST. Both direct readers to the Mendeley data deposit. Searches of public repository indexes and the local Downloads, Documents and temporary directories did not locate a separate copy of the MATLAB files. The thesis supplied 22 individual experimental curves. I read the line vertices of Figures 58 and 59, excluded the mean curves, calibrated each panel against its axes, and checked amplitude means and sample standard deviations against Tables 5 and 6. All four group means and SDs agree within 0.011 dB. The plots show the peak within the displayed sweep. The sample maxima may differ from an interpolated resonance fitted by the authors.

Only the 20 cN·m/10 mN figure includes both measurement protocols. The drawing order in the PDF does not identify acquisition order. The fixed first-four/last-three comparison, a matched four-cell raw-data comparison and confirmation of the exact raw run IDs remain outstanding. We observe two protocols described by the authors. Cross-file deduplication requires their original files. The Student t leave-one-out result for the low-torque cell uses three training rebuilds. A population coverage rate cannot be estimated precisely from four test cases. The beam curves constrain response variability on repeat assembly. Inferring a population of joint properties, predicting a hidden location with a finite-element model and making full-vehicle load decisions require additional measurements. [Original dataset](https://data.mendeley.com/datasets/p4fg6snh3r/1) · [Author’s research article](https://doi.org/10.1016/j.ymssp.2021.108172)

For a vehicle programme, the practical decision occurs when test personnel disconnect a payload and install it again. A model calibrated on one mounting can carry its parameter estimates forward, but the prediction for the newly installed article must allow for mounting-dependent scatter. A validation split by physical assembly can evaluate whether the predicted spread is both adequate and narrow enough to change a load decision.

## Reproduction

Use Python with PyMuPDF, NumPy and SciPy. Download the institutional thesis linked above; the extraction script checks its SHA-256. From this folder run the two commands below. The second can also be run directly with the retained CSV. Its independent posterior simulation reproduces the closed-form bounds within 0.005 dB.

```sh
python3 extract_figure_peaks.py /path/to/teloli_thesis.pdf figure_peaks.csv
python3 score.py
python3 plot.py
```

[Original protocol](protocol.md) · [Observed peaks](figure_peaks.csv) · [All fold predictions and checks](scores.json)
