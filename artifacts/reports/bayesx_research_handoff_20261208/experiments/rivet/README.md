# What transfers when the rivet position changes?

**Carrying the measured response from the original assembly over to the modified one produced a median absolute error of 8.70 dB, a factor of 2.72 in magnitude.** This is a measured negative control for direct transfer. Its scope is one pair of curves for corresponding virtual-point directions. The authors applied a Z-directed force at the interface on plate B and observed the X acceleration at the interface on plate A. Changing the location of the connection changed how the same two plates responded. [Small-dataset paper, Figure 12](https://doi.org/10.1016/j.ymssp.2025.112487)

| Quantity across 100–900 Hz | Result |
|---|---:|
| Median absolute magnitude error | 8.70 dB |
| Root-mean-square magnitude error in dB | 15.44 dB |
| Error in the largest magnitude anywhere in the band | +1.24 dB |
| Frequency of the largest sampled response, original → modified | 646 → 361 Hz |
| Median absolute error by consecutive 200 Hz blocks | 5.71 / 12.97 / 4.92 / 22.35 dB |

A single envelope peak nearly matches while the largest responses occur 285 Hz apart. This matters when the applied load spectrum concentrates near a particular frequency. The peak locations refer to the largest point on each 1 Hz sampled curve. Identifying one as the shifted version of the same physical mode would require shape information. There is one configuration pair here. The 801 frequency points describe a spectrum and do not supply 801 independent validation cases.

## Evidence and reproducibility

The [protocol](protocol.md) fixes the frequency band, baseline and scores. Source review disqualified the larger paper's Figure 9 for amplitude comparison because the authors explicitly say its drive and response coordinates differ. An amendment identified the small paper's matched Figure 12 before the curves were digitised. Its caption gives no installation force for the example. [Larger paper, Figure 9 and footnote 7](https://doi.org/10.1016/j.ymssp.2025.113478)

The vector extraction uses the middle of the printed curve stroke on a 1 Hz grid and calibrates the axes using the printed frequency and log-amplitude grid lines. Median full stroke span was 0.63–0.64 dB for both curves. An independent check used colours in a rendered image at 130 frequencies outside the legend. At the 127 frequencies where both traces were visible, the pixel and vector methods gave 11.45 and 11.46 dB median error, respectively. These values are for the check subset. The table above uses the full registered band. [Digitised spectral magnitudes](fig12-curves.csv) · [Full scores](copy-result.json) · [Independent extraction check](pixel-check.json)

To reproduce, download the [authors' PDF](https://www.ladisk.si/data/pdf/Dynamic%20substructuring%20based%20identification%20of%20the%20rivet%20squeezing%20force.pdf). The SHA-256 in the output identifies the edition. With NumPy and PyMuPDF installed, run the commands from this directory.

```sh
python3 score_figure.py /path/to/paper.pdf
python3 check_pixels.py /path/to/paper.pdf
```

## Primary three-force transfer test

The requested physical comparison requires the complex component response matrices for both configurations, the original assembly measurements, the new assembly measurements, and their impact and response coordinate maps. These are distributed in the CC BY 4.0 small release as one 4,098,086,664-byte file named `data.h5`. The publisher's catalog lists SHA-256 `a2c6dc4a77aca4193ffea69309d3964715998184dbf5f085c55f75bfaa3c120b`. The public file download and documented API file/ZIP routes returned HTTP 403 from this computer. Public archive-cache and content-object range requests also returned 403. We verified the catalog and the paper PDFs. We could not read the HDF5 payload. [Data and coordinate schema](https://data.mendeley.com/datasets/sgmxhdc599/1) · [Repository API](https://data.mendeley.com/api/docs/)

The paper reports **inverse** identification of the force used to install three rivets at 8.3, 10.8 and 15 kN from measurements of the modified assembly. Our **forward** test would predict each modified assembly's vibration using the original assembly for calibration. Its joint identification, deterministic frequency-based substructuring and Bayesian predictive scores remain unavailable. The published example supplies paired response magnitudes but omits the force label, phases and component matrices necessary to perform that update. The observed 8.70 dB measures the penalty for direct transfer on one pictured example. It cannot establish the benefit or failure of Bayesian joint updating.

On 8 December the publisher's page in Chrome showed the [individual 3.82 GiB measurement download](https://data.mendeley.com/public-files/datasets/sgmxhdc599/files/fe544147-a1dc-4eda-a2fe-83ce1f68354c/file_downloaded) and a 2.03 GiB complete archive. The browser connection reset before the individual download action executed. Chrome subsequently had no reachable window and the in-app browser connection was unavailable. A check of Downloads and temporary storage found no completed or partial measurement file.
