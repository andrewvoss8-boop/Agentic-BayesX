"""Cross-check vector extraction against rendered printed colour curves."""
import argparse
import csv
import json
from pathlib import Path

import fitz
import numpy as np


def rendered_samples(page, frequencies):
    scale = 8
    rect = fitz.Rect(137, 321, 424, 411)
    pixmap = page.get_pixmap(matrix=fitz.Matrix(scale,scale),clip=rect,alpha=False)
    rgb = np.frombuffer(pixmap.samples,dtype=np.uint8).reshape(pixmap.height,pixmap.width,3)
    out = []
    # Axes independently read off the printed image. Exclude the axis border.
    x_at_200, x_at_900 = 169.47, 391.68
    zero_decade, decade_spacing = 341.72, 21.84
    y_pdf = (np.arange(pixmap.height) + pixmap.y + 0.5)/scale
    inside = (y_pdf>322.2) & (y_pdf<409.7)
    for f in frequencies:
        x = x_at_200 + (f-200)*(x_at_900-x_at_200)/700.
        col = int(round(scale*x-pixmap.x-0.5))
        red, green, blue = rgb[:,col,:].T
        is_original = (red<80) & (green<80) & (blue<80)
        is_alternate = (red>180) & (green<105) & (blue<105)
        row=[]
        for mask in [is_original, is_alternate]:
            yy=y_pdf[mask & inside]
            row.append(20*(zero_decade-np.median(yy))/decade_spacing if len(yy) else np.nan)
        out.append(row)
    return np.array(out)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf',type=Path)
    args=parser.parse_args()
    root=Path(__file__).parent
    with (root/'fig12-curves.csv').open() as file:
        data=list(csv.DictReader(file))
    # This region clears the legend. Rendering overlaps make some pixels invisible.
    frequency=np.arange(250,900,5)
    with fitz.open(args.pdf) as doc:
        pixel=rendered_samples(doc[11],frequency)
    vector=np.array([[float(data[h-100][key]) for key in
                      ('original_db_re_1_per_kg','alternate_db_re_1_per_kg')] for h in frequency])
    difference=np.abs(pixel-vector)
    check={}
    for i,system in enumerate(['original','alternate']):
        valid=np.isfinite(difference[:,i])
        check[system]={'readable_columns':int(valid.sum()),'attempted_columns':len(valid),
                       'median_abs_pixel_vs_vector_db':float(np.nanmedian(difference[:,i])),
                       'p90_abs_pixel_vs_vector_db':float(np.nanpercentile(difference[:,i],90))}
    common=np.isfinite(pixel).all(axis=1)
    check['common_column_score']={
        'n':int(common.sum()),
        'pixel_median_abs_transfer_error_db':float(np.median(np.abs(pixel[common,0]-pixel[common,1]))),
        'vector_median_abs_transfer_error_db':float(np.median(np.abs(vector[common,0]-vector[common,1])))}
    (root/'pixel-check.json').write_text(json.dumps(check,indent=2)+'\n')
    print(json.dumps(check,indent=2))


if __name__=='__main__':
    main()
