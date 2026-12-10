"""Score transfer of the source-assembly curve in Vrtač et al., Fig. 12."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path

import fitz
import numpy as np


def span_segments(drawing):
    segments = []
    for item in drawing["items"]:
        control = np.asarray([tuple(p) for p in item[1:]])
        if item[0] == "l":
            pts = control
        elif item[0] == "c":
            t = np.linspace(0, 1, 13)[:, None]
            a, b, c, d = control
            pts = (1-t)**3*a + 3*(1-t)**2*t*b + 3*(1-t)*t**2*c + t**3*d
        else:
            raise ValueError(f"Unknown segment {item[0]}")
        segments.extend(zip(pts[:-1], pts[1:]))
    return np.asarray(segments)


def trace_at(segments, xgrid):
    p0, p1 = segments[:, 0], segments[:, 1]
    ymid, yspan = [], []
    for x in xgrid:
        hit = ((p0[:, 0] <= x) & (x < p1[:, 0])) | ((p1[:, 0] <= x) & (x < p0[:, 0]))
        if not hit.any():
            raise ValueError(f"Gap in curve at PDF coordinate {x}")
        a, b = p0[hit], p1[hit]
        y = a[:, 1] + (b[:, 1]-a[:, 1])*(x-a[:, 0])/(b[:, 0]-a[:, 0])
        ymid.append(np.median(y))
        yspan.append(y.max()-y.min())
    return np.asarray(ymid), np.asarray(yspan)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--output", type=Path, default=Path(__file__).parent)
    args = parser.parse_args()
    doc = fitz.open(args.pdf)
    page = doc[11]
    assert "Fig. 12. FRFs of the assembled systems" in page.get_text()
    drawings = page.get_drawings()
    plot = fitz.Rect(137.725, 321.654, 423.421, 410.358)
    # Isolate the vector curves, which have thousands of line/Bezier elements.
    curves = [v for v in drawings if len(v["items"]) > 1000 and
              plot.contains(fitz.Point(v["rect"].x1 - 1, v["rect"].y0))]
    assert len(curves) == 2
    lookup = {tuple(v["fill"]): v for v in curves}
    # Horizontal grid lines denote base-10 decades. Interior vertical ticks
    # at 200 and 900 Hz avoid the clipped outside edges of the axes.
    def grid_center(d):
        r = drawings[d]["rect"]
        return np.array([(r.x0+r.x1)/2, (r.y0+r.y1)/2])
    x200 = grid_center(218)[0]
    x900 = grid_center(260)[0]
    y1 = grid_center(299)[1]
    decade = (grid_center(278)[1] - y1)/3
    freq = np.arange(100.,901.)
    x = x200 + (freq-200.)/700.*(x900-x200)
    db, span = {}, {}
    for name, fill in [("original", (0., 0., 0.)), ("alternate", (1., 0., 0.))]:
        y, width = trace_at(span_segments(lookup[fill]), x)
        db[name] = 20*(y1-y)/decade
        span[name] = 20*width/decade
    e = db["original"] - db["alternate"]
    out = {
        "paper": "10.1016/j.ymssp.2025.112487", "page": 12, "figure": 12,
        "pdf_sha256": sha256(args.pdf.read_bytes()).hexdigest(),
        "response": "magnitude of virtual-point X acceleration on A from Z force on B",
        "rivet_installation_force": "unspecified in figure",
        "grid_hz": {"start": 100, "stop": 900, "step": 1, "n": len(freq)},
        "median_abs_db": float(np.median(abs(e))),
        "rmse_db": float(np.sqrt(np.mean(e**2))),
        "signed_peak_magnitude_error_db": float(db["original"].max()-db["alternate"].max()),
        "peak_frequency_hz": {k: int(freq[np.argmax(v)]) for k,v in db.items()},
        "block_median_abs_db": {},
        "stroke_span_median_and_p90_db": {k:list(np.percentile(v,[50,90])) for k,v in span.items()},
        "axis_points_per_decade": float(decade),
        "axis_points_per_hz": float((x900-x200)/700)
    }
    for lo in (100,300,500,700):
        mask = (freq>=lo) & ((freq<lo+200) if lo<700 else (freq<=lo+200))
        out["block_median_abs_db"][str(lo)] = float(np.median(abs(e[mask])))
    dest=args.output
    dest.mkdir(parents=True, exist_ok=True)
    (dest/"copy-result.json").write_text(json.dumps(out, indent=2)+"\n")
    with (dest/"fig12-curves.csv").open("w") as f:
        w=csv.writer(f)
        w.writerow(["frequency_Hz","original_db_re_1_per_kg","alternate_db_re_1_per_kg"])
        w.writerows(zip(freq.astype(int),db["original"].round(5),db["alternate"].round(5)))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
