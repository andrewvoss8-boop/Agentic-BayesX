"""Transfer a scalar amplitude adjustment between NASA's two previously seen pilot curves."""
import csv
import json
import math
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parent
DRIVES = ("11101X", "11110Y")


def read_residuals(name, low, high, visible_only):
    residuals = []
    with (ROOT / "inputs" / (name + ".csv")).open() as file:
        for row in csv.DictReader(file):
            if not low <= float(row["f_hz"]) <= high:
                continue
            if visible_only and (row["test_flag"] or row["fem_flag"]):
                continue
            model = float(row["fem_log10_g_per_lbf"])
            observed = float(row["test_log10_g_per_lbf"])
            if math.isfinite(model) and math.isfinite(observed):
                residuals.append(20 * (observed - model))
    return residuals


def score(values, adjustment):
    errors = [abs(value - adjustment) for value in values]
    return {"mean_abs_db": mean(errors), "median_abs_db": median(errors)}


def compare(low, high, visible_only):
    residuals = {name: read_residuals(name, low, high, visible_only) for name in DRIVES}
    trials = []
    for source, target in (DRIVES, DRIVES[::-1]):
        adjustment = median(residuals[source])
        test = residuals[target]
        trials.append({"source": source, "target": target, "adjustment_db": adjustment,
                       "source_columns": len(residuals[source]), "target_columns": len(test),
                       "baseline": score(test, 0), "transfer": score(test, adjustment),
                       "target_fitted_diagnostic_only": score(test, median(test))})
    return {"band_hz": [low, high], "visible_only": visible_only, "trials": trials}


if __name__ == "__main__":
    for band in [(45, 200), (45, 150), (150, 200)]:
        for visible in [True, False]:
            print(json.dumps(compare(*band, visible), allow_nan=False))
