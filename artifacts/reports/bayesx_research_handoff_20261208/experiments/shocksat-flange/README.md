# Can a sensor across the flange improve the rest of the spacecraft prediction?

One upper sensor improved our estimate of a broad correction to NASA's FEM at some stations. At the same four-sensor budget, moving the fourth sensor across the flange improved the conditioned field at **21 of 42** hidden upper stations. The typical paired change was **−0.012 dB**. Geometry alone did not identify a consistently better fourth measurement.

| Observations and model | Error in signed band correction | Error along the corrected curve |
|---|---:|---:|
| NASA FEM alone | 6.40 dB | 11.49 dB |
| Four lower sensors, median offset | 4.27 dB | 10.38 dB |
| Four lower sensors, conditioned residual field | 3.72 dB | 10.11 dB |
| Three lower plus one upper, median offset | 3.42 dB | 10.26 dB |
| Three lower plus one upper, conditioned residual field | 3.57 dB | 10.20 dB |

Each cell summarises the same upper response sites. Within each curve the primary target is its signed median test/FEM difference over a 50 Hz band. The last column first computes pointwise absolute dB errors within that band. Both columns take medians within and then across sites. The four bands span 50–250 Hz. The original 10.01 dB NASA score used a different full-band aggregation and a different set of nodes. This experiment uses one structure, two hammer drives and data already opened for the preceding survey. It is a retrospective grouped holdout.

The field conditions a common offset plus an exponentially correlated discrepancy using a fixed geometry-based length of 16.51 in. For the three-lower/one-upper layout, nominal 95% intervals for the band statistic covered 97.5% of observations when weighted equally by site. Median full width was 35.22 dB. That coverage gives little evidence that an engineer can safely reduce a load margin. The field was competitive with the simple offset, and neither reconstructed the detailed response well. Its covariance acts on magnitude residuals. It does not change a stiffness, recover phase or measure load.

The fourth sensors chosen by the frozen geometric rule were lower node 8106 and upper node 2103. The first three lower nodes were 9201, 8108 and 8102. No axis of 2103 was a target in any layout. The two methods with the same sensor layout saw the same responses.

[Protocol](protocol.md) · [All predictions](predictions.csv) · [Paired and per-drive results](results.json) · [Survey source and digitisation check](../../tier4-result/README.md)

Run `python score.py` in this directory to reproduce the results using `signed-residuals.npz`, NumPy and SciPy. The extraction script takes the pinned foundation study and NASA comparison-plot directory, and checks every one of the 262 earlier locked errors before retaining signed differences.
