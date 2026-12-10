"""Summarize the registered NASA magnitude errors against documented survey locations."""
import argparse
import csv
import json
import math
from pathlib import Path
from statistics import median

from openpyxl import load_workbook


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("instrument_deck", type=Path)
    parser.add_argument("survey_workbook", type=Path)
    args = parser.parse_args()
    xyz = {}
    for line in args.instrument_deck.read_text().splitlines():
        if line.startswith("GRID "):
            assert int(line[16:24]) == 0
            xyz[int(line[8:16])] = tuple(float(line[c:c+8]) for c in (24, 32, 40))
    sheet = load_workbook(args.survey_workbook, read_only=True, data_only=True)["FF_ShockSat"]
    rows = list(sheet.values)
    level_names = {r[5]: r[6].strip() for r in rows[1:12]}
    locations = {r[1]: str(r[4]) for r in rows if isinstance(r[1], int)}
    folder = Path(__file__).parent
    scored = json.loads((folder/"tier4_results.json").read_text())["rows"]
    out = []
    for r in scored:
        node, drive = r["node"], int(r["drive"][:-1])
        if node == drive and r["axis"] == r["drive"][-1]:
            continue
        assert r["qa_pass"] and node in locations and drive in xyz
        level = node // 1000
        distance = math.dist(xyz[node], xyz[drive])
        out.append(dict(drive=r["drive"], node=node, axis=r["axis"], group=level,
                        group_name=level_names[level], location=locations[node],
                        x_in=xyz[node][0], y_in=xyz[node][1], z_in=xyz[node][2],
                        distance_in=distance, error_db=r["m1_median_abs_db"]))
    assert len(out) == 262 and len({r["node"] for r in out}) == 76
    with (folder/"survey-locations.csv").open("w",newline="") as file:
        writer=csv.DictWriter(file,fieldnames=list(out[0]))
        writer.writeheader()
        writer.writerows(out)
    for drive in ("11101X","11110Y","both"):
        cases = [x for x in out if drive=="both" or x["drive"]==drive]
        cuts={"under 12 in":lambda x:x["distance_in"]<12,
              "12 to under 24 in":lambda x:12<=x["distance_in"]<24,
              "24 in and up":lambda x:24<=x["distance_in"],
              "upper groups 1 to 7":lambda x:x["group"]<=7,
              "lower groups 8 to 11":lambda x:x["group"]>=8}
        for name,select in cuts.items():
            numbers = [r["error_db"] for r in cases if select(r)]
            print(drive,name,len(numbers),round(median(numbers),3))


if __name__=="__main__":
    main()
