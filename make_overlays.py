"""Overlay the generated values on Figure 3D of the article PDF (page 7).

Left: the figure as published. Right: the same crop with
  - every dot that replay.py reproduces circled in red,
  - the generated value drawn as a black cross: x = 501.905 + 11.5403 z[j] of R's set.seed(42); rnorm(1001),
    and, for the dots on the y ramp, y = 240.473 - 0.2926 (640 - j); a dot off the ramp keeps its own y,
  - extracted dots that are not reproduced circled in grey (none among the extracted dots; touching dots were not extracted and have no marker),
  - the stream positions and constants labelled.

Writes overlays/figure_3_overlay.png and a close-up overlays/figure_3_zoom_ramp.png.
Needs PyMuPDF, NumPy and matplotlib; reads compare.csv (written by replay.py) and the dots CSV.
"""
import csv
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1038--s44271-025-00278-7.pdf"
DOTS = HERE / "PMC12263421-fig3d-dots.csv"
OUT = HERE / "overlays"
PAGE = 6                 # page 7 (0-based index)
ZOOM = 6                 # render scale (pixels per pt)
TOL_X, TOL_Y = 0.0025, 0.0035   # the tolerances replay.py uses
RED = "#d62728"
TITLE = "Figure 3: {n} of {m} dots reproduced by R set.seed(42); rnorm(1001)"


def render(page, clip, zoom=ZOOM):
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=clip)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]


def load():
    gen = {r["dot"]: r for r in csv.DictReader(open(HERE / "compare.csv"))}
    rows = []
    for r in csv.DictReader(open(DOTS)):
        g = gen.get(r["dot"])
        d = {"dot": r["dot"], "x": float(r["x_pt"]), "y": float(r["y_pt"]), "j": r["stream_index"],
             "x_gen": None, "y_gen": None, "dx": None, "dy": None}
        if g and g["x_pt_generated"] != "":
            d["x_gen"], d["dx"] = float(g["x_pt_generated"]), d["x"] - float(g["x_pt_generated"])
            if abs(d["dx"]) > TOL_X:
                d["x_gen"] = d["dx"] = None
        if d["x_gen"] is not None and g["y_pt_generated"] != "" and r["y_rule"] == "ramp":
            d["y_gen"], d["dy"] = float(g["y_pt_generated"]), d["y"] - float(g["y_pt_generated"])
            if abs(d["dy"]) > TOL_Y:
                d["y_gen"] = d["dy"] = None
        rows.append(d)
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    rows = load()
    rep = [r for r in rows if r["x_gen"] is not None]       # reproduced (x; y too on the ramp)
    oth = [r for r in rows if r["x_gen"] is None]
    ramp = [r for r in rep if r["y_gen"] is not None]
    page = fitz.open(PDF)[PAGE]
    # the + at the generated position: generated x always, generated y on the ramp, otherwise the dot's own y
    cx = [r["x_gen"] for r in rep]
    cy = [r["y_gen"] if r["y_gen"] is not None else r["y"] for r in rep]
    pj = [int(r["j"]) for r in rep]
    rj = [int(r["j"]) for r in ramp]

    # crop: panel D with axes, tick labels and the x label (found from the dots, with margins)
    xs, ys = [r["x"] for r in rows], [r["y"] for r in rows]
    clip = fitz.Rect(min(xs) - 33, min(ys) - 20, max(xs) + 14, max(ys) + 27.5)
    img = render(page, clip)
    ext = [clip.x0, clip.x1, clip.y1, clip.y0]
    w_in = 6.0
    h_in = w_in * clip.height / clip.width + 0.9
    fig, axes = plt.subplots(1, 2, figsize=(2 * w_in, h_in), dpi=130)
    for ax in axes:
        ax.imshow(img, extent=ext, interpolation="lanczos")
        ax.set_xlim(clip.x0, clip.x1)
        ax.set_ylim(clip.y1, clip.y0)
        ax.axis("off")
    axes[0].set_title("Figure 3D as published", fontsize=11)
    axes[1].set_title(TITLE.format(n=len(rep), m=len(rows)), fontsize=11)
    ax = axes[1]
    if oth:
        ax.scatter([r["x"] for r in oth], [r["y"] for r in oth], s=34, facecolors="none", edgecolors="0.45", linewidths=0.7)
    ax.scatter([r["x"] for r in rep], [r["y"] for r in rep], s=34, facecolors="none", edgecolors=RED, linewidths=0.7)
    ax.scatter(cx, cy, s=12, marker="+", color="black", linewidths=0.6)
    label = (f"x of all {len(rep)} dots: draws {min(pj)}-{max(pj)}, 501.905 + 11.5403 z\n"
             f"y of {len(ramp)} dots: draws in 349-640, 240.473 - 0.2926 (640 - j)")
    ax.text((clip.x0 + clip.x1) / 2 + 8, clip.y0 + 1, label, ha="center", va="top", fontsize=7, color=RED,
            bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=RED, lw=0.4))
    handles = [
        Line2D([], [], ls="", marker="o", mfc="none", mec=RED, label="published dot, reproduced"),
        Line2D([], [], ls="", marker="+", color="black", label="generated value"),
        Line2D([], [], ls="", marker="o", mfc="none", mec="0.45", label="extracted dot, not reproduced"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=8, frameon=False)
    dmax = max([abs(r["dx"]) for r in rep] + [abs(r["dy"]) for r in ramp])
    fig.text(0.5, 0.045, f"largest |published - generated| in this figure: {dmax:.4f} pt (PDF points; 1 pt = 1/72 inch)",
             ha="center", fontsize=7.5, color="0.3")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.1, wspace=0.03)
    fig.savefig(OUT / "figure_3_overlay.png")
    plt.close(fig)

    # close-up of the densest 20 x 20 pt window of ramp dots, to show that the crosses sit on the dots
    px, py = np.array([r["x"] for r in ramp]), np.array([r["y"] for r in ramp])
    best = max(((np.sum((abs(px - a) < 10) & (abs(py - b) < 10)), a, b) for a in px for b in py))
    _, a, b = best
    zc = fitz.Rect(a - 10, b - 10, a + 10, b + 10)
    zimg = render(page, zc, 30)
    fz, az = plt.subplots(figsize=(5, 5.6), dpi=130)
    az.imshow(zimg, extent=[zc.x0, zc.x1, zc.y1, zc.y0], interpolation="lanczos")
    sel = [r for r in rep if zc.x0 < r["x"] < zc.x1 and zc.y0 < r["y"] < zc.y1]
    az.scatter([r["x"] for r in sel], [r["y"] for r in sel], s=150, facecolors="none", edgecolors=RED, linewidths=0.9)
    az.scatter([r["x_gen"] for r in sel], [r["y_gen"] if r["y_gen"] is not None else r["y"] for r in sel],
               s=70, marker="+", color="black", linewidths=0.9)
    az.set_xlim(zc.x0, zc.x1)
    az.set_ylim(zc.y1, zc.y0)
    az.axis("off")
    az.set_title("Figure 3D close-up (20 x 20 pt): red ring = published dot,\n"
                 "black + = generated value (501.905 + 11.5403 z, 240.473 - 0.2926 (640 - j))", fontsize=8)
    fz.tight_layout()
    fz.savefig(OUT / "figure_3_zoom_ramp.png")
    plt.close(fz)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")), f"{len(rep)} of {len(rows)} reproduced, max diff {dmax:.4f}")


if __name__ == "__main__":
    main()
