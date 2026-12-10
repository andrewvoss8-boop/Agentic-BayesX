"""Compare upper accelerance envelopes on the already scored elevator target."""
import json
import statistics
from collections import defaultdict
from pathlib import Path

directory = Path(__file__).resolve().parent
scores = json.loads((directory / "external-scores.json").read_text())
# The frozen Bayes calculation added Gaussian discrepancy with a 6 dB SD.
# The upper end of its central 90% interval is the one-sided 95th percentile.
matched_margin = statistics.NormalDist(sigma=6).inv_cdf(0.95)
methods = [
    ("nominal_plus_6db", "nominal", 6.0),
    ("updated_plus_6db", "deterministic", 6.0),
    ("updated_plus_matched_gaussian_margin", "deterministic", matched_margin),
    ("bayesian_upper_endpoint", "upper90", 0.0),
]

results = {}
for arm in ("base", "extra"):
    observations = [row for row in scores["rows"] if row["arm"] == arm]
    results[arm] = []
    for method, column, allowance in methods:
        by_site = defaultdict(list)
        missed = []
        for row in observations:
            headroom = row[column] + allowance - row["observed"]
            by_site[row["site"]].append(headroom)
            if headroom < 0:
                missed.append(f"{row['site']}{row['direction']}")
        minimum_headroom = min(min(values) for values in by_site.values())
        typical_headroom = statistics.median(statistics.median(values) for values in by_site.values())
        results[arm].append({
            "method": method,
            "allowance_added_to_column_db": allowance,
            "exceedances": len(missed),
            "measured_directions": len(observations),
            "worst_shortfall_db": max(0.0, -minimum_headroom),
            "median_signed_headroom_equal_site_db": typical_headroom,
            "missed": missed,
        })
(directory / "margin-review.json").write_text(json.dumps(results, indent=2) + "\n")
for arm, rows in results.items():
    print(arm, [(row["method"], row["exceedances"], round(row["median_signed_headroom_equal_site_db"], 3))
                for row in rows])
