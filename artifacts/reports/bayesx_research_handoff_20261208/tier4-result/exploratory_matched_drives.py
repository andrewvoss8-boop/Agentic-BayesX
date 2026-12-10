"""Post-hoc audit of the model-unit conversion using like-for-like excitation directions."""
import argparse
import csv
import json
import sys
from pathlib import Path
from statistics import mean, median


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("study", type=Path)
    parser.add_argument("plots", type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(args.study / "code"))
    import nasa_pch
    import tier4_study as scorer

    assert scorer.lock_ok() == (True, [])
    folder = Path(__file__).parent
    locked = json.loads((folder / "tier4_results.json").read_text())
    assert locked["aggregate"]["M2_median_db"] is None
    punches = {}
    anchors = {}
    for drive in scorer.DRIVES:
        punch = nasa_pch.parse(str(args.plots / f"SOL_111_Free_Free_Force_{drive}.pch"))
        punches[drive] = punch
        _, both, _ = scorer.unit_factor(punch)
        anchors[drive] = next(value for key, value in both.items() if key.endswith(drive))
    assert max(anchors.values()) - min(anchors.values()) <= 0.05
    unit = mean(anchors.values())
    fem = scorer.fem_frf.FEM()
    damping = fem.zeta("measured_interp")
    summary = []
    for original in locked["rows"]:
        drive, node, axis = (original[key] for key in ("drive", "node", "axis"))
        if (drive, node, axis) in scorer.SEEN:
            continue
        file = args.plots / (drive + "_Impact_Comparison") / original["file"]
        row = scorer.score_plot(str(file), fem, drive, damping, punches[drive], unit)
        assert abs(row["m1_median_abs_db"] - original["m1_median_abs_db"]) < 1e-9
        keep = row["qa_pass"] and abs(row["anchor_residual_decades"]) <= 0.1
        summary.append(dict(drive=drive, node=node, axis=axis, anchor_ok=keep,
                            residual_decades=row["anchor_residual_decades"],
                            m2_db=row["m2_median_abs_db"]))
    with (folder / "exploratory-matched-drives.csv").open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(summary[0]))
        writer.writeheader()
        writer.writerows(summary)
    good = [r for r in summary if r["anchor_ok"]]
    coverage = len(good) / len(summary)
    print("Post-hoc only", anchors, "eligible", len(summary), "passed", len(good),
          "fraction", coverage, "reportable exploratory median (dB)",
          median(r["m2_db"] for r in good) if coverage >= scorer.M2_COVERAGE_MIN else None)


if __name__ == "__main__":
    main()
