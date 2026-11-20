# Regenerate the dot positions of Figure 3D of PMC12263421 in base R (same recipe as replay.py).
#   set.seed(42); z <- rnorm(1001)
#   x_pt = 501.905 + 11.5403 * z[j + 1]     (j = stream index of the dot, 0-based)
#   y_pt = 240.473 - 0.2926 * (640 - j)     (dots whose y_rule is "ramp")
# Run:  Rscript replay.R     (exits non-zero on any mismatch; compare.csv is written by replay.py)

d <- read.csv("PMC12263421-fig3d-dots.csv", stringsAsFactors = FALSE)
d <- d[!is.na(d$stream_index), ]
tol_x <- 0.0025
tol_y <- 0.0035

set.seed(42)
z <- rnorm(1001)

gx <- 501.905 + 11.5403 * z[d$stream_index + 1]
ok_x <- sum(abs(d$x_pt - gx) <= tol_x)

r <- d[d$y_rule == "ramp", ]
gy <- 240.473 - 0.2926 * (640 - r$stream_index)
ok_y <- sum(abs(r$y_pt - gy) <= tol_y)

cat(sprintf("x positions: %d of %d dots reproduced\n", ok_x, nrow(d)))
cat(sprintf("y positions: %d of %d ramp dots reproduced\n", ok_y, nrow(r)))
n <- nrow(d) + nrow(r)
cat(sprintf("\n%d of %d claimed values reproduced in R.\n", ok_x + ok_y, n))
quit(status = if (ok_x + ok_y == n) 0 else 1)
