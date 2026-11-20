"""Read the plotted dots of Figure 3D (page 7) from the article PDF and write the published-values CSV.

Needs PyMuPDF (`pip install pymupdf`) and the PDF in sources/ (the open-access PDF of the article:
https://pmc-oa-opendata.s3.amazonaws.com/PMC12263421.2/PMC12263421.2.pdf). The output
`PMC12263421-fig3d-dots.csv` is committed, so `replay.py` and `checks.py` do not need either.

Each participant dot is drawn as three concentric filled outlines (16, 12 and 9 path items; the grey
or, where the dot lies under the shaded band, the tan versions). A dot is accepted when three
consecutive drawing items have these item counts and centres within 0.004 pt of each other. Dots
that touch another dot are drawn as one merged outline and are not used.

Columns: dot (order of drawing), pdf_item (index of the first outline among the page's drawing
items), x_pt, y_pt (centre of the dot in PDF points, mean of the three outlines), then
stream_index and y_rule (see below).

stream_index: the dots are drawn in increasing stream order, so a dot's draw number is taken as the
nearest value of the seed-42 stream, a + b * z[j], within TOL pt, with the draw numbers strictly
increasing in drawing order (longest such chain). A dot with no candidate in that chain gets an
empty stream_index and is not claimed. The stream itself is generated in replay.py.

y_rule: "ramp" when y_pt equals Y0 - STEP * (640 - j) for the dot's own stream index j (within
TOL_Y pt), "displaced" when it does not (its y_pt then lies on that lattice at another k).
"""
import csv
import sys
from pathlib import Path

import fitz
import numpy as np

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1038--s44271-025-00278-7.pdf"
OUT = HERE / "PMC12263421-fig3d-dots.csv"
PLOT = fitz.Rect(465, 145, 545, 250)     # Figure 3D plot area on page 7 (PDF points)
A, B, TOL = 501.905, 11.5403, 0.0025     # x_pt = A + B * z[j]; same constants as replay.py
Y0, STEP, TOL_Y = 240.473, 0.2926, 0.0035
sys.path.insert(0, str(HERE))
from replay import r_set_seed, rnorm_std  # noqa: E402  (the NumPy port of R's rnorm)

page = fitz.open(PDF)[6]
items = []
for i, d in enumerate(page.get_cdrawings(extended=True)):
    r = d.get("rect")
    if r is None or d.get("type") != "f":
        continue
    r = fitz.Rect(r)
    if PLOT.contains(r):
        items.append((i, len(d["items"]), (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))

dots, k = [], 0
while k + 2 < len(items):
    t = items[k:k + 3]
    if [u[1] for u in t] == [12, 9, 16] and np.ptp([u[2] for u in t]) < 0.004 and np.ptp([u[3] for u in t]) < 0.004:
        dots.append((t[0][0], float(np.mean([u[2] for u in t])), float(np.mean([u[3] for u in t]))))
        k += 3
    else:
        k += 1

z = rnorm_std(r_set_seed(42), 1001)
pred = A + B * z
cands = [np.flatnonzero(np.abs(pred - x) <= TOL) for _, x, _ in dots]
# longest strictly increasing chain of (dot, candidate) pairs: best[d][c] = chain length ending there
best, prev = [], []
for d, cs in enumerate(cands):
    row, pr = {}, {}
    for c in cs:
        bl, bp = 1, None
        for d0 in range(d):
            for c0, l0 in best[d0].items():
                if c0 < c and l0 + 1 > bl:
                    bl, bp = l0 + 1, (d0, c0)
        row[c], pr[c] = bl, bp
    best.append(row)
    prev.append(pr)
assign = [None] * len(dots)
end = max(((l, d, c) for d, row in enumerate(best) for c, l in row.items()))
_, d, c = end
while True:
    assign[d] = int(c)
    p = prev[d][c]
    if p is None:
        break
    d, c = p

with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["dot", "pdf_item", "x_pt", "y_pt", "stream_index", "y_rule"])
    for n, ((i, x, y), j) in enumerate(zip(dots, assign), 1):
        rule = "" if j is None else ("ramp" if 349 <= j <= 640 and abs(y - (Y0 - STEP * (640 - j))) <= TOL_Y else "displaced")
        w.writerow([n, i, repr(round(x, 5)), repr(round(y, 5)), "" if j is None else j, rule])
# tick labels of the two axes of panel D (centre of each label's box), for the axis calibration in checks.py
AXIS = fitz.Rect(440, 140, 560, 270)
with open(HERE / "PMC12263421-fig3d-axis-labels.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["text", "x_centre_pt", "y_centre_pt"])
    for x0, y0, x1, y1, t, *_ in page.get_text("words"):
        if fitz.Rect(x0, y0, x1, y1).intersects(AXIS) and t in {"-2", "0", "2", "0.25", "0.50", "0.75", "1.00"}:
            w.writerow([t, repr(round((x0 + x1) / 2, 4)), repr(round((y0 + y1) / 2, 4))])
print(f"{len(dots)} isolated dots; {sum(j is not None for j in assign)} assigned a stream index; wrote {OUT.name}")
