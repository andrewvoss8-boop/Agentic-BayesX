# Can small axis errors explain the glider's cross-axis response?

## Result

No. On the withheld aft-fuselage vertical accelerometer, the three sideways centreline hammer inputs have measured peaks at 10.0 Hz of 1.57, 4.90 and 1.11 m/s²/N. The nominal FEM with independent arbitrary hammer and sensor tilt up to 5° gives upper bounds at 10 Hz of 0.064, 0.110 and 0.057 m/s²/N. Even its maximum anywhere from 5 to 50 Hz is only 0.64, 1.12 and 0.52 m/s²/N. The measured peak exceeds the generous orientation bound in every case.

At the 5° cap, between 88% and 95% of the measured response energy lies at frequency lines where the bound is exceeded. The residual response energy that cannot be explained by any orientations inside the cap remains at least 73% in relative RMS. Fits trained on the centreline fuselage vertical sensor at other hammer sites also predict poorly at the aft fuselage. Their FRAC values on held hammer sites are 0.10, 0.01 and 0.09 for drives 28, 29 and 31 respectively. These results describe the nominal linear FEM response and the selected measurements. They do not rule out actual mechanical changes or larger misalignment.

One repeated 28 −Y impact closely reproduced the 10 Hz peak at node 4. The peak amplitudes differed by 0.21 dB and the complex FRAC was 0.944. At a different vertical tail sensor, the measured shape has a peak near the same frequency. The released Nastran deck has elastic mode 2 at 9.503 Hz. The authors report a 9.94 Hz asymmetric in-plane wing bending mode with tail roll. Frequency proximity suggests a mode-shape question. It does not establish that this mode creates the observed vertical response. [Authors' dissertation, §3.2.4 and Table 3.4](https://pure.tudelft.nl/ws/portalfiles/portal/289387036/Jurisson2026.pdf#page=108) · [Orientation protocol](protocol.md) · [Sealed complex curves and bounds](results.json)

## What was evaluated

We recomputed the nominal 30-mode, 2%-damped transfer as a full 3×3 complex acceleration-per-force matrix. For each centreline lateral blow, a dot-product maximization bounds all hammer and sensor directions inside cones of 1°, 3° and 5°. The bound permits orientation to vary by frequency and therefore is more generous than one constant mounting-angle fit. Separate held-site constant-angle fits used node 2. Node 4 had already been measured in the prior symmetry experiment. Node 29's response was sealed for the present analysis. It is the physical application site of the node 29 input, so that row is a useful repeatability and locality diagnostic, not an independent spatial prediction.

As an independent check on the force angle, the measured cross-axis FRFs at node 4 from the *other* impact directions were used to bound 5° hammer leakage. The result at 31 −Y's 10 Hz line was 0.083 m/s²/N, compared with the 1.11 m/s²/N vertical response measured on the sideways impact. This check still assumes the different impacts share accurately known sensor geometry and that the selected force records have compatible normalization.

The released FEM's nearest elastic mode is suggestive, but its mode shape contains no adequate vertical cross-axis coupling at the target. The next discriminating measurement is a complex, phase-consistent mode shape at multiple centreline and wing sensors around 10 Hz, together with sensor-axis survey and repeated hammer-force records. Determine whether the observed response has the spatial phase pattern of the published asymmetric wing/tail mode before attributing it to structure, suspension or measurement mapping.

## Reproduction

The prediction JSON was sealed with SHA-256 `d1ea5f6db3842603c9819e53d16f14d241eee5a0f335ba29e7632c45b08d2199` before scoring nodes 4 and 29. The source spectra are in the external-reference subset identified in [the reproduction guide](../../notes/reproduction.md). Use the same scratch input directory as `experiments/glider/external.py`.

```sh
python3 experiments/glider-orientation/orientation.py predict /path/to/scratch
python3 experiments/glider-orientation/orientation.py score /path/to/scratch --sealed-hash d1ea5f6db3842603c9819e53d16f14d241eee5a0f335ba29e7632c45b08d2199
python3 experiments/glider-orientation/measured-hammer-check.py /path/to/scratch
```

The measurement normalizes force and response into FRFs. Shared scale and measured repeatability do not identify what physical mechanism couples lateral force to vertical acceleration. The 5° result is a model-based bound under the released coordinates and nominal linear FEM.
