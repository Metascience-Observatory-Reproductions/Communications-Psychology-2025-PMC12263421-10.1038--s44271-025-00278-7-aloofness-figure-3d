"""Consistency checks for the Figure 3D dots of PMC12263421 (Knep et al., Communications Psychology 2025).

Reads PMC12263421-fig3d-dots.csv, PMC12263421-fig3d-axis-labels.csv and compare.csv (written by
replay.py) and prints numbered observations. Needs numpy and scipy. Observations 1-4 use only the
dot positions; 5-6 call replay.py's NumPy port of R's rnorm for the control streams.
"""
import csv
from pathlib import Path

import numpy as np
from scipy import stats

import replay as R

HERE = Path(__file__).resolve().parent
dots = list(csv.DictReader(open(HERE / "PMC12263421-fig3d-dots.csv", encoding="utf-8")))
axis = {r["text"] + ("_y" if float(r["x_centre_pt"]) < 460 else "_x"): (float(r["x_centre_pt"]), float(r["y_centre_pt"]))
        for r in csv.DictReader(open(HERE / "PMC12263421-fig3d-axis-labels.csv", encoding="utf-8"))}
x = np.array([float(r["x_pt"]) for r in dots])
y = np.array([float(r["y_pt"]) for r in dots])
j = np.array([int(r["stream_index"]) for r in dots])
rule = np.array([r["y_rule"] for r in dots])
n = len(dots)

print("1. Dots read from the PDF (page 7, panel D)")
print(f"   {n} isolated participant dots (three concentric outlines each); drawn in increasing stream index: "
      f"{bool(np.all(np.diff(j) > 0))}; stream indices {j.min()}-{j.max()}")
inr = (j >= 349) & (j <= 640)
print(f"   {int(inr.sum())} dots have a stream index inside 349-640 and {int((~inr).sum())} outside it; "
      f"y rule 'ramp': {int((rule == 'ramp').sum())}, 'displaced': {int((rule == 'displaced').sum())}")

blk = [(366, 376), (454, 466), (468, 479)]
print("   the screen's own blocks (draws " + ", ".join(f"{a}-{b}" for a, b in blk) + f") contain {int(sum(((j >= a) & (j <= b)).sum() for a, b in blk))} of these dots")

print("\n2. The y positions lie on one equally spaced lattice")
k = np.round((R.Y0 - y) / R.STEP).astype(int)
res = y - (R.Y0 - R.STEP * k)
p0 = 2 * R.TOL_Y / R.STEP
print(f"   y_pt = {R.Y0} - {R.STEP} * k with integer k: {int((np.abs(res) <= R.TOL_Y).sum())} of {n} dots within {R.TOL_Y} pt "
      f"(a position off the lattice would fit by chance in {100 * p0:.1f}% of cases); max |residual| {np.abs(res).max():.4f} pt")
print(f"   k ranges {k.min()}-{k.max()}; distinct k among the {n} dots: {len(set(k.tolist()))} "
      f"(drawing {n} levels independently from the {k.max() + 1} levels 0-{k.max()} would leave about "
      f"{(k.max() + 1) * (1 - (1 - 1 / (k.max() + 1)) ** n):.0f} distinct)")
c0, c1 = axis["0_y"], axis["1.00_y"]
print(f"   spacing of the y-axis labels '0' and '1.00': {c0[1] - c1[1]:.2f} pt = {(c0[1] - c1[1]) / R.STEP:.1f} lattice steps "
      f"(label centres are only approximate tick positions)")

print("\n3. Which stream index each y belongs to")
inr_idx = np.flatnonzero(inr)
hit = int((rule[inr_idx] == "ramp").sum())
print(f"   inside 349-640, y = ramp value of the dot's own index (k = 640 - j): {hit} of {len(inr_idx)} dots")
print(f"   chance level for one dot: {100 * p0:.1f}%; probability of at least {hit} of {len(inr_idx)}: "
      f"10^{stats.binom.logsf(hit - 1, len(inr_idx), p0) / np.log(10):.0f}")
print("   dots whose y is the ramp value of a different index (stream index -> index whose ramp value it carries):")
off = np.flatnonzero(rule == "displaced")
pairs = sorted((int(j[i]), 640 - int(k[i])) for i in off)
print("   " + ", ".join(f"{a}->{b}" for a, b in pairs))
print(f"   all carried indices lie inside 349-640: {all(349 <= b <= 640 for _, b in pairs)}; "
      f"pairs that exchange their y values: " + ", ".join(f"{a}<->{b}" for a, b in pairs if (b, a) in pairs and a < b))

print("\n4. x axis scale")
b_label = (axis["2_x"][0] - axis["0_x"][0]) / 2
print(f"   labels '0' and '2' are {axis['2_x'][0] - axis['0_x'][0]:.2f} pt apart: {b_label:.3f} pt per unit; "
      f"the fitted B is {R.B} ({100 * (R.B / b_label - 1):+.1f}%); x = 0 at label centre {axis['0_x'][0]:.2f} pt, "
      f"fitted A = {R.A} ({R.A - axis['0_x'][0]:+.2f} pt)")

print("\n5. Control streams: do other seeds or shifted streams also place stream values at the dots?")
z42 = R.rnorm_std(R.r_set_seed(42), 1001)
def share(zz):
    pred = R.A + R.B * zz
    return float(np.mean([np.min(np.abs(pred - v)) <= R.TOL_X for v in x]))
others = [share(R.rnorm_std(R.r_set_seed(s), 1001)) for s in range(200) if s != 42]
print(f"   share of the {n} dots within {R.TOL_X} pt of some value of rnorm(1001): seed 42 = {share(z42):.3f}; "
      f"199 other seeds (0-199): mean {np.mean(others):.3f}, max {np.max(others):.3f}")
shift = {s: float(np.mean([abs(R.A + R.B * z42[j[i] + s] - x[i]) <= R.TOL_X for i in range(n) if 0 <= j[i] + s < 1001]))
         for s in (-3, -2, -1, 1, 2, 3)}
print("   share of dots matching the value s places away from the assigned index (seed 42): "
      + ", ".join(f"s={s:+d}: {v:.3f}" for s, v in shift.items()))
print(f"   x_pt residuals of the {n} dots: standard deviation {np.std(x - (R.A + R.B * z42[j])):.5f} pt, max {np.abs(x - (R.A + R.B * z42[j])).max():.4f} pt "
      f"(mean spacing of the 1001 stream values on the page: {(R.B * (z42.max() - z42.min())) / 1000:.3f} pt)")

print("\n6. Correlation of the plotted dots (paper: 'rho = -0.13, p < 0.001', n = 1001)")
val_y = -y     # larger value = higher on the page
rho, p = stats.spearmanr(x, val_y)
print(f"   Spearman rho of the {n} isolated dots: {rho:.3f} (p = {p:.2f})")
jj = np.arange(349, 641)
rho2, p2 = stats.spearmanr(z42[jj], 640 - jj)
print(f"   Spearman rho of the full generated set (z[349..640] against the levels k = 640 - j, {len(jj)} pairs): {rho2:.3f} (p = {p2:.2f})")
