"""Read measured peaks from vector lines in Teloli's public doctoral thesis."""
import csv
import hashlib
from pathlib import Path
import sys

import fitz

PDF_HASH = "32103d271f774ae2a760a1b4f12de2584607e680bdf7802eecda61d5a2b33ee3"


def extract(page, indices, x_bounds, y_bounds, left_hz, right_hz, lower_db, upper_db):
    drawings = page.get_drawings()
    # Read from the published axis grid itself for each panel. PDF y increases down.
    left, right = (drawings[n]["rect"].x0 for n in x_bounds)
    bottom, top = (drawings[n]["rect"].y0 for n in y_bounds)
    for index in indices:
        path = drawings[index]
        segments = path["items"]
        assert all(segment[0] == "l" for segment in segments)
        points = [segments[0][1]] + [segment[2] for segment in segments]
        peak = min(points, key=lambda point: point.y)
        assert points[0].x < peak.x < points[-1].x
        hz = left_hz + (right_hz-left_hz) * (peak.x-left)/(right-left)
        db = lower_db + (upper_db-lower_db) * (peak.y-bottom)/(top-bottom)
        yield index, hz, db


def main(thesis, output):
    assert hashlib.sha256(thesis.read_bytes()).hexdigest() == PDF_HASH
    doc = fitz.open(thesis)
    # In Fig. 58 each grey solid and dashed line is one observed sweep.
    # Both black means are excluded. In Fig. 59 left lines are coloured, right grey.
    panels = [
        (58, 162, range(164,178,2), (6,17), (18,23), 1720,1775,-35,-10,80,10,'rebuild'),
        (58, 162, range(165,178,2), (6,17), (18,23), 1720,1775,-35,-10,80,250,'rebuild'),
        (59, 163, range(139,143), (3,10), (11,17), 1700,1770,-40,-10,20,10,'rebuild'),
        (59, 163, range(280,284), (144,151), (152,158), 1700,1770,-40,-10,20,10,'retighten'),
    ]
    with output.open("w",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(['figure','path_index','torque_cNm','excitation_mN','protocol','peak_hz','peak_mobility_db'])
        for fig,p,idx,xb,yb,x1,x2,y1,y2,torque,force,group in panels:
            for i,hz,db in extract(doc[p],idx,xb,yb,x1,x2,y1,y2):
                writer.writerow([fig,i,torque,force,group,f"{hz:.4f}",f"{db:.4f}"])


if __name__ == "__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]))
