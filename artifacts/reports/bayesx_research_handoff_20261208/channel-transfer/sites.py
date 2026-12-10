"""Test sensor placement against an axis-matched reference on development impacts."""
import csv
import itertools

import numpy as np

from analyze import ROOT, load_drives


def site_scores(source, target, sites, axes):
    output = []
    for i in range(len(target)):
        distance = np.linalg.norm(sites - sites[i], axis=1)
        others = np.flatnonzero((distance > 0) & (axes == axes[i]))
        nearest = others[np.argsort(distance[others], kind="stable")[:3]]
        assert len(nearest) == 3
        population = np.median(target[others], axis=0)
        nearby = np.median(target[nearest], axis=0)
        source_population = np.median(source[others], axis=0)
        known_site = population + np.median(source[i] - source_population)
        output.append([np.median(np.abs(target[i] - prediction))
                       for prediction in (population, nearby, known_site)])
    # First weight each channel equally within its site, then weight every site equally.
    unique = np.unique(sites, axis=0)
    errors = np.array(output)
    per_site = [np.median(errors[np.all(sites == site, axis=1)], axis=0) for site in unique]
    return np.median(per_site, axis=0)


def main():
    drives = load_drives()
    with np.load(sorted((ROOT / "inputs").glob("*.npz"))[0]) as data:
        channels = data["daq"]
    with (ROOT / "inputs/channel_map.csv").open() as file:
        rows = [r for r in csv.DictReader(file) if r["configuration"] == "tap_impact"
                and r["quantity"] == "acceleration" and int(r["daq_channel"]) in channels]
    by_channel = {int(row["daq_channel"]): row for row in rows}
    assert len(rows) == len(by_channel) == len(channels)
    sites = np.array([[float(by_channel[c][key]) for key in ("x_in","y_in","z_in")]
                      for c in channels])
    axes = np.array([by_channel[c]["structural_axis"].lstrip("+-") for c in channels])
    with (ROOT / "site-scores.csv").open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["source","target","same_axis_population_db","three_nearest_db",
                         "same_site_previously_measured_db"])
        for src, dst in itertools.permutations(drives, 2):
            writer.writerow([src, dst, *site_scores(drives[src], drives[dst], sites, axes)])


if __name__ == "__main__":
    main()
