"""Compute descriptive band splits after scoring. Reproduce each locked M1 first."""
import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("study", type=Path, help="Pinned foundation study directory")
    parser.add_argument("plots", type=Path, help="NASA FRF_Verification directory")
    parser.add_argument("results", type=Path, help="Unmodified tier4_results.json")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(args.study / "code"))
    import digitize_frf as dg
    import tier4_study as study

    assert study.lock_ok() == (True, [])
    original = json.loads(args.results.read_text())
    with args.output.open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["drive", "node", "axis", "file", "m1_db_46p79_to_150_Hz",
                         "m1_db_150_to_200_Hz", "m1_db_46p79_to_258p38_Hz"])
        for row in original["rows"]:
            key = row["drive"], row["node"], row["axis"]
            if key in study.SEEN or not row["qa_pass"]:
                continue
            image = dg.load_rgb(args.plots / (row["drive"] + "_Impact_Comparison") / row["file"])
            r0, r1, c0, c1 = dg.find_panel(image)
            panel = image[r0:r1 + 1, c0:c1 + 1]
            grid = [r + r0 for r in dg._grid_lines(panel, axis=0) if 3 < r < r1 - r0 - 3]
            anchor = min(grid, key=lambda r: abs(r - (r0 + r1) // 2))
            cal = dg.calibrate(image, 50.0, 50.0, 0.0, anchor)
            legend = (int(cal.r1 - 0.13 * (cal.r1 - cal.r0)), cal.r1,
                      int(cal.c1 - 0.25 * (cal.c1 - cal.c0)), cal.c1)
            curves = dg.extract(image, cal, {"test": "black", "fem": "red"}, exclude_boxes=[legend])
            dg.classify_gaps(curves, "test", "fem")
            dg.classify_gaps(curves, "fem", "test")
            frequencies = curves["test"]["f_hz"]
            test, fem = [dg.band_smooth_power(frequencies, curves[k]["log10_centre"], study.SMOOTH_HZ)
                         for k in ("test", "fem")]
            scores = [dg.compare(frequencies, test, fem, lo, hi)["median_abs_db"]
                      for lo, hi in [(study.BAND[0], 150), (150, 200), study.BAND]]
            assert np.isclose(scores[-1], row["m1_median_abs_db"], rtol=0, atol=1e-9), key
            writer.writerow([*key, row["file"], *scores])


if __name__ == "__main__":
    main()
