"""Leave one channel-drive pair out. Development data, deterministic, magnitude only."""
import csv
import itertools
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent


def load_drives():
    drives = {}
    grid, channels = None, None
    for file in sorted((ROOT / "inputs").glob("*.npz")):
        with np.load(file, allow_pickle=False) as data:
            if grid is None:
                grid, channels = data["freqs"], data["daq"]
            np.testing.assert_array_equal(grid, data["freqs"])
            np.testing.assert_array_equal(channels, data["daq"])
            amplitude = np.abs(data["H1"])
            assert len(np.unique(channels)) == len(channels)
            assert np.all(np.isfinite(amplitude) & (amplitude > 0))
            drives[file.stem.removesuffix("_N65536")] = 20 * np.log10(amplitude)
    return drives


def predict_errors(source, target):
    errors = []
    for index in range(len(target)):
        others = np.arange(len(target)) != index
        population = np.median(target[others], axis=0)
        source_offset = source[index] - np.median(source[others], axis=0)
        predictions = [population, population + np.median(source_offset),
                       population + source_offset]
        errors.append([np.median(np.abs(target[index] - pred)) for pred in predictions])
    return np.array(errors)


def main():
    drives = load_drives()
    with (ROOT / "scores.csv").open("w", newline="") as file:
        out = csv.writer(file)
        out.writerow(["source", "target", "population_db", "broadband_channel_db",
                      "frequency_specific_db", "channels_improved_broadband",
                      "channels_improved_frequency_specific"])
        for src, dst in itertools.permutations(drives, 2):
            errors = predict_errors(drives[src], drives[dst])
            gains = (errors[:, 1:] < errors[:, :1]).sum(axis=0)
            out.writerow([src, dst, *np.median(errors, axis=0), *gains])


if __name__ == "__main__":
    main()
