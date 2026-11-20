"""Regenerate the dot positions of Figure 3D of PMC12263421 from R's set.seed(42); rnorm(1001).

Paper: Knep et al., "Social aloofness is associated with non-social explore-exploit decisions",
Communications Psychology (2025), https://doi.org/10.1038/s44271-025-00278-7

PMC12263421-fig3d-dots.csv holds the centre of every isolated participant dot in the PDF
(x_pt, y_pt in PDF points), the stream index each dot was matched to and whether its y is the
ramp value of that index (extract_dots.py).
This script regenerates the positions with NumPy only:

    set.seed(42)
    z <- rnorm(1001)
    x_pt <- 501.905 + 11.5403 * z                          # horizontal position of draw j (0-based)
    y_pt <- 240.473 - 0.2926 * (640 - (349:640))           # vertical position of draws 349-640

and compares every dot with them. R's generator is implemented here from its documented algorithm
(set.seed scrambling, Mersenne Twister, two uniforms per normal, Wichura's AS241 inverse normal);
`Rscript replay.R` gives the same numbers from R itself.

The dot centres are read from vector outlines, so there are no printed digits to compare with: a dot
is counted as reproduced when its published position is within TOL_PT of the generated one
(0.0025 pt for x, 0.0035 pt for y; the three outlines of one dot differ by up to 0.002 pt).

Run:  python replay.py      (needs only numpy; writes compare.csv; exits non-zero on any mismatch)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "PMC12263421-fig3d-dots.csv"
A, B = 501.905, 11.5403              # x_pt = A + B * z[j]
Y0, STEP = 240.473, 0.2926           # y_pt = Y0 - STEP * k, k = 640 - j (k = 0..290, i.e. y = k / 290)
TOL_X, TOL_Y = 0.0025, 0.0035


# ---------------------------------------------------------------- R's RNG, in NumPy -------
def r_set_seed(seed):
    """R's set.seed(seed) for the default Mersenne-Twister: scramble, then load the state."""
    s = seed & 0xFFFFFFFF
    for _ in range(50):
        s = (69069 * s + 1) & 0xFFFFFFFF
    words = []
    for _ in range(625):
        s = (69069 * s + 1) & 0xFFFFFFFF
        words.append(s)
    key = np.array(words[1:], dtype=np.uint32)   # words[0] is R's dummy[0] (mti), reset to 624
    rs = np.random.RandomState()
    rs.set_state(("MT19937", key, 624, 0, 0.0))
    return rs


def unif_rand(rs, n):
    """n uniforms in (0, 1) as R's unif_rand(): 32-bit word * 2^-32, nudged off 0 and 1."""
    w = rs.randint(0, 2**32, size=n, dtype=np.uint32).astype(np.float64)
    u = w * 2.3283064365386963e-10
    i32 = 2.328306437080797e-10
    return np.where(u <= 0.0, 0.5 * i32, np.where(1.0 - u <= 0.0, 1.0 - 0.5 * i32, u))


def _poly(coefs, x):
    r = 0.0
    for c in reversed(coefs):
        r = r * x + c
    return r


def qnorm(p):
    """Wichura's AS241 (PPND16), as in R's qnorm()."""
    q = p - 0.5
    if abs(q) <= 0.425:
        r = 0.180625 - q * q
        return q * _poly([3.3871328727963666080, 1.3314166789178437745e+2, 1.9715909503065514427e+3,
                          1.3731693765509461125e+4, 4.5921953931549871457e+4, 6.7265770927008700853e+4,
                          3.3430575583588128105e+4, 2.5090809287301226727e+3], r) / \
            _poly([1.0, 4.2313330701600911252e+1, 6.8718700749205790830e+2, 5.3941960214247511077e+3,
                   2.1213794301586595867e+4, 3.9307895800092710610e+4, 2.8729085735721942674e+4,
                   5.2264952788528545610e+3], r)
    r = p if q < 0 else 1.0 - p
    r = np.sqrt(-np.log(r))
    if r <= 5.0:
        r -= 1.6
        val = _poly([1.42343711074968357734, 4.63033784615654529590, 5.76949722146069140550,
                     3.64784832476320460504, 1.27045825245236838258, 2.41780725177450611770e-1,
                     2.27238449892691845833e-2, 7.74545014278341407640e-4], r) / \
            _poly([1.0, 2.05319162663775882187, 1.67638483018380384940, 6.89767334985100004550e-1,
                   1.48103976427480074590e-1, 1.51986665636164571966e-2, 5.47593808499534494600e-4,
                   1.05075007164441684324e-9], r)
    else:
        r -= 5.0
        val = _poly([6.65790464350110377720, 5.46378491116411436990, 1.78482653991729133580,
                     2.96560571828504891230e-1, 2.65321895265761230930e-2, 1.24266094738807843860e-3,
                     2.71155556874348757815e-5, 2.01033439929228813265e-7], r) / \
            _poly([1.0, 5.99832206555887937690e-1, 1.36929880922735805310e-1, 1.48753612908506148525e-2,
                   7.86869131145613259100e-4, 1.84631831751005468180e-5, 1.42151175831644588870e-7,
                   2.04426310338993978564e-15], r)
    return -val if q < 0 else val


def rnorm_std(rs, n):
    """n standard normals as R's default 'Inversion': two uniforms per normal."""
    big = 134217728.0
    out = np.empty(n)
    for k in range(n):
        u1, u2 = unif_rand(rs, 2)
        u = float(int(big * u1)) + u2
        out[k] = qnorm(u / big)
    return out


def main():
    z = rnorm_std(r_set_seed(42), 1001)               # set.seed(42); rnorm(1001)
    rows = list(csv.DictReader(open(DATA, encoding="utf-8")))
    out = []
    nx = ny = x_ok = y_ok = nd = 0
    for r in rows:
        if r["stream_index"] == "":
            continue
        j = int(r["stream_index"])
        px, py = float(r["x_pt"]), float(r["y_pt"])
        gx = A + B * z[j]
        dx = px - gx
        nx += 1
        x_ok += abs(dx) <= TOL_X
        row = {"dot": r["dot"], "stream_index": j,
               "x_pt_published": r["x_pt"], "x_pt_generated": repr(float(gx)),
               "x_pt_diff": "0" if dx == 0 else f"{dx:.2e}",
               "y_pt_published": r["y_pt"], "y_pt_generated": "", "y_pt_diff": ""}
        if r["y_rule"] == "ramp":
            gy = Y0 - STEP * (640 - j)
            dy = py - gy
            ny += 1
            y_ok += abs(dy) <= TOL_Y
            row["y_pt_generated"] = repr(float(gy))
            row["y_pt_diff"] = "0" if dy == 0 else f"{dy:.2e}"
        if r["y_rule"] == "displaced":     # not claimed: y is the ramp value of another index
            nd += 1
            if 349 <= j <= 640:            # the ramp is only defined for draws 349-640
                row["y_pt_generated"] = repr(float(Y0 - STEP * (640 - j)))
                row["y_pt_diff"] = f"{py - (Y0 - STEP * (640 - j)):.2e}"
        out.append(row)
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(f"x positions: {x_ok} of {nx} dots within {TOL_X} pt of A + B * z[j]")
    print(f"y positions: {y_ok} of {ny} dots on the ramp within {TOL_Y} pt of Y0 - STEP * (640 - j)")
    print(f"{nd} further dots have a y that is not the ramp value of their own stream index (listed, not claimed)")
    print(f"\n{x_ok + y_ok} of {nx + ny} claimed values reproduced ({nx} x positions, {ny} y positions).")
    return 0 if (x_ok == nx and y_ok == ny and nx > 0) else 1


if __name__ == "__main__":
    sys.exit(main())
