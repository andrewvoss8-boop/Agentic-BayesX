# Reproduce the December research results

Run the commands from the directory containing this packet’s `experiments/`, `channel-transfer/` and `tier4-result/` folders. Many scripts write files beside themselves. Use a disposable copy of the packet for reruns and compare with the saved outputs. The original prediction hashes below identify what was scored. Reprocessing a revealed target is a replay. A new blind test needs a fresh target and a new protocol. [Scientific conclusions and study boundaries](../experiments/README.md)

## Checks that work offline

The following commands use Python 3’s standard library and read only the handoff files. The first loop compares each saved prediction and protocol with the digests recorded at scoring or prediction. The second independently recomputes the primary NASA magnitude score. It excludes both previously viewed driving points, as the locked scorer did.

```sh
python3 - <<'PY'
import hashlib
import json
from pathlib import Path
from statistics import median

studies = [
    ("glider", "", "sealed_prediction_sha256"),
    ("glider", "external-", "sealed_predictions_sha256"),
    ("glider", "symmetry-", "sealed_sha256"),
    ("glider-field", "", "seal"),
]
for folder, prefix, key in studies:
    location = Path("experiments") / folder
    prediction = (location / (prefix + "predictions.json")).read_bytes()
    protocol = (location / (prefix + "protocol.md")).read_bytes()
    score = json.loads((location / (prefix + "scores.json")).read_text())
    assert hashlib.sha256(prediction).hexdigest() == score[key]
    assert hashlib.sha256(protocol).hexdigest() == json.loads(prediction)["protocol_sha256"]
    print(folder, prefix, score[key])

tier = json.loads(Path("tier4-result/tier4_results.json").read_text())
eligible = [row for row in tier["rows"]
            if row["qa_pass"] and row["drive"] != str(row["node"]) + row["axis"]]
assert len(eligible) == 262
assert median(r["m1_median_abs_db"] for r in eligible) == tier["aggregate"]["M1_median_db"]
assert tier["aggregate"]["M2_median_db"] is None
print(tier["aggregate"]["M1_median_db"], tier["aggregate"]["verdict"])
PY
```

| Prediction file | Original SHA-256 |
|---|---|
| Glider inner-wing strain | `d9240484e8f398af7193ae84f0f5764a60c7047f51b7bd2f71e418785e4ba7b4` |
| Glider calibrated elevator | `091c7835430c698265027831383483b957b4f8934956cb3a8771a70a7b6115e7` |
| Glider symmetry follow-up, elevator and aft fuselage | `30d07f8e59030fecbcc83e82a4211901a714c24b8af89909702b79d96b729fef` |
| Glider mid-wing virtual sensor | `6f07326cfbe837a9285d717b646105b01c085957f3bde86746fd05a35c2602e3` |

The handoff audit also recomputed the four-study seals, all seven input Git blob IDs and SHA-256 hashes in the channel/drive manifests, every published symmetry site-median and coverage count, all four virtual-sensor peak-amplitude summaries and the per-layout/per-drive flange error summaries. It independently recovered the Orion group frequency standard deviations from 22 plotted sweeps and the rivet median error from 801 exported frequencies. The inner-wing `verify.py` passed its grouped score, rigid-field and constant-curvature checks. These are offline arithmetic, provenance and operator checks. They leave the reported unit, independence and model limitations in effect.

## Earlier NASA experiments

The upstream study is pinned to commit `3cf9db18b9abf7bdd2ba78095afb6585a84b7289`. The 2,025,227,962-byte NASA ZIP contains many unrelated items. For Tier 4 the original run retrieved 268 members representing 71,017,347 compressed bytes and 200,227,031 uncompressed bytes. On the handoff Mac, all 268 files in the temporary cache matched the manifest SHA-256 and byte counts, and all eight study lock-file digests matched the pinned sources. [Pinned study](https://github.com/andrewvoss8-boop/Agentic-BayesX/tree/3cf9db18b9abf7bdd2ba78095afb6585a84b7289/artifacts/reports/shocksat_burst_survey_foundation_20261116) · [Original archive](https://mediaex-server.larc.nasa.gov/shocksat/FEM_and_CAD.zip) · [Run, versions and two byte ranges](../tier4-result/provenance.json) · [268 raw-file hashes](../tier4-result/raw-input-manifest.json) · [Lock](../tier4-result/prereg_lock.json)

- The June development-channel and earlier driving-point checks can be rerun with `python3 channel-transfer/analyze.py`, `python3 channel-transfer/sites.py`, and `python3 drive-transfer/analyze.py`. All seven inputs are included. Their manifests give their corresponding upstream paths. Interpret the Test07 short-window result alongside the original physical-strike audit. [Input files and hashes](../channel-transfer/provenance.json) · [Driving-point manifest](../drive-transfer/provenance.json) · [Strike timing](measurement-audit.md)
- For a Tier 4 replay from scratch, use the pinned repo tree, including its sibling remesh matrices and modal-twin measurements. The pinned study’s `out/fetch_plan.json` names the members and ranges for `tier4_frf_verification_plots`. A full extraction of the named archive members is equivalent when checked against the manifest. From the pinned study directory run `python3 -I code/tier4_study.py --plots "$NASA_PLOTS"`, then `python3 -I check.py`. Set `NASA_PLOTS` to the extracted `FEM/Correlation/FRF_Verification`. The recorded environment used Python 3.12.16, NumPy 2.3.5 and Pillow 13.0.0. The checker also consumes previously recorded rehearsal outputs. [Tier 4 score and interpretation](../tier4-result/README.md)
- From the packet root, use `python3 tier4-result/band_audit.py "$NASA_STUDY" "$NASA_PLOTS" tier4-result/tier4_results.json tier4-result/band-diagnostics.csv` and `python3 tier4-result/exploratory_matched_drives.py "$NASA_STUDY" "$NASA_PLOTS"`. Here `NASA_STUDY` is the pinned foundation study directory. For the coordinate join, run `python3 tier4-result/location_audit.py "$INSTRUMENT_DECK" "$SURVEY_XLSX"`; the final section of the Tier 4 report identifies both original ZIP members. This join uses openpyxl. The post-hoc unit check reproduced all M1 values while all 262 absolute anchors failed.
- The flange comparison runs from retained data with `python3 experiments/shocksat-flange/score.py` using NumPy and SciPy. To regenerate its signed residuals first, use `python3 experiments/shocksat-flange/extract.py "$NASA_STUDY" "$NASA_PLOTS"`. It checks every one of the 262 earlier errors before retaining the signed traces. [Flange inputs, outputs and protocol](../experiments/shocksat-flange/README.md)

## Glider source data and runs

Set `GLIDER_RAW` to a scratch directory. Run `python3 experiments/glider/fetch.py "$GLIDER_RAW"`. The input list names five members of the 283,421,505-byte ground-test ZIP, including the 93,318,183-byte internal FRF export, eigenvectors, BDF and reference geometry. For calibrated tests run `python3 experiments/glider/check_reference.py "$GLIDER_RAW"`. It streams the additional 69,644,412-byte compressed reference member, verifies the complete 496,570,817-byte extracted payload and creates `ref_selected.unv`. Allow at least this much temporary working space in addition to the retained input files. For mid-wing section recovery extract `Sensor calibration/Loads modelling/LoadCalib.mat` from the companion release’s 49,424,275-byte `Sensor calibration.zip`. Point `GLIDER_CAL` at this 24,848-byte file. Its SHA-256 is `55185c272a53e234881c53d288000b29dd32784f24c79678691e2c6ab9653c5f`. [Ground archive](https://doi.org/10.4121/2c7ef9a5-d749-4b82-a63e-bde7d15d213e.v2) · [Calibration archive](https://doi.org/10.4121/0c3fcef0-5b63-480c-ae40-3ff726c657e9.v1) · [Member sizes and CRCs](../experiments/glider/source.json) · [Calibration check](diana-archive-check.json)

For each `predict → score` pair below, use that pair’s printed prediction-file SHA-256 for `SEAL`. A different numeric library can change the last digits and therefore the file digest. Compare regenerated numbers with the archived scores as well as checking the original hashes above. The Mac’s available `manimc` interpreter used for handoff verification reported Python 3.12.14, NumPy 2.5.3 and SciPy 1.18.1.

```sh
python3 experiments/glider/run.py predict "$GLIDER_RAW"
python3 experiments/glider/run.py score "$GLIDER_RAW" --sealed-hash "$SEAL"
python3 experiments/glider/verify.py "$GLIDER_RAW"
python3 experiments/glider/compare_systems.py "$GLIDER_RAW"

python3 experiments/glider/external.py predict "$GLIDER_RAW"
python3 experiments/glider/external.py score "$GLIDER_RAW" --sealed-hash "$SEAL"
python3 experiments/glider/training_check.py "$GLIDER_RAW"
python3 experiments/glider/margin_review.py
python3 experiments/glider/calibrated-envelope.py

python3 experiments/glider/symmetry_ablation.py "$GLIDER_RAW"
python3 experiments/glider/symmetry_transfer.py predict "$GLIDER_RAW"
python3 experiments/glider/symmetry_transfer.py score "$GLIDER_RAW" --sealed-hash "$SEAL"

python3 experiments/glider-field/field.py predict "$GLIDER_RAW" --calibration "$GLIDER_CAL"
python3 experiments/glider-field/field.py score "$GLIDER_RAW" --seal "$SEAL"
```

The sensitivity script verifies the original elevator predictions numerically before scoring the new fuselage target. The envelope figure additionally enforces the original elevator byte hash and uses Matplotlib. Regenerate that figure from the saved original elevator files in a separate copy if a replay’s byte hash changes. The internal-gauge scores remain on the exported amplitude scale. [Glider controls](../experiments/glider/README.md) · [Virtual-sensor assumptions](../experiments/glider-field/README.md)

## Assembly studies

- **Orion beam.** `python3 experiments/orion/score.py` uses the retained 22-row CSV. `python3 experiments/orion/plot.py` draws the figure. To reproduce the vector extraction run `python3 experiments/orion/extract_figure_peaks.py "$ORION_THESIS" experiments/orion/figure_peaks.csv` with PyMuPDF. The 39,189,537-byte thesis matches `32103d271f774ae2a760a1b4f12de2584607e680bdf7802eecda61d5a2b33ee3`. The publisher’s individual MATLAB sweeps were unavailable. Acquisition order and the complete four-cell raw-data comparison remain unresolved. [Thesis](https://repositorio.unesp.br/server/api/core/bitstreams/f967032d-472a-4909-8628-6d94b51e3105/content#page=163) · [Measured peaks](../experiments/orion/figure_peaks.csv) · [Protocol and limits](../experiments/orion/README.md)
- **Riveted plates.** The matched Figure 12 negative control uses the small-release companion paper, 2,932,515 bytes, SHA-256 `d898d5a920766d54fa4c24dbdeb48a2c271a6e12450654bfbc056e7bd9eb0e54`. Run `python3 experiments/rivet/score_figure.py "$RIVET_PDF"` then `python3 experiments/rivet/check_pixels.py "$RIVET_PDF"` with NumPy and PyMuPDF. The forward three-force comparison requires the 4,098,086,664-byte `data.h5`, expected SHA-256 `a2c6dc4a77aca4193ffea69309d3964715998184dbf5f085c55f75bfaa3c120b`. The download previously failed. The HDF5 matrices and a completed forward solver run are absent. [Figure source](https://www.ladisk.si/data/pdf/Dynamic%20substructuring%20based%20identification%20of%20the%20rivet%20squeezing%20force.pdf) · [Data release](https://data.mendeley.com/datasets/sgmxhdc599/1) · [Digital extraction and access record](../experiments/rivet/README.md)

## Temporary files on the original Mac

The December 8 handoff checked the following scratch inputs. The read-only seal and score checks above work on another machine without them. These directories can disappear when temporary storage is cleaned.

| Mac scratch path | Contents |
|---|---|
| `/private/tmp/bayesx-tier4-dec06/artifacts/reports/shocksat_burst_survey_foundation_20261116` | Selective pinned study, including the frozen package. Matrices and measured modes sit in sibling report directories. |
| `/private/tmp/bayesx-tier4-dec06-raw/FEM/Correlation/FRF_Verification` | Extracted NASA plots, decks and punch files. `/private/tmp/bayesx-modal-instrumentation.blk` and `/private/tmp/bayesx-survey-coordinates.xlsx` hold the additional geometry inputs. |
| `/private/tmp/bayesx-diana-test` and `/private/tmp/bayesx-LoadCalib.mat` | Five ground-test source members, the 9.9 MiB selected calibrated spectra, and the separate static calibration. |
| `/private/tmp/bayesx-orion-thesis` and `/private/tmp/bayesx-rivet-small.pdf` | The two source PDFs used for numerical figure extraction. Their byte digests were checked in this handoff. |

The acquired files came from the versioned public sources above. This handoff did not provision cloud storage or verify an external backup. [Storage, costs and restore design](../storage-and-compute.md)
