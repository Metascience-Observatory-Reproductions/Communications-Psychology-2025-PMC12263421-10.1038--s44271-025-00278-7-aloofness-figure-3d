# Reproducing data in "Social aloofness is associated with non-social explore-exploit decisions" with a random number generator

**Summary**

- **What:** the horizontal positions ("component 1") of the 206 isolated grey participant dots in Figure 3D (page 7 of the PDF) are reproduced by R's `set.seed(42); rnorm(1001)`, as `501.905 + 11.5403 * z[j]`, to within 0.0025 pt (the largest difference is 0.0024 pt; the dots' own outlines differ by up to 0.002 pt). The dots are drawn in increasing draw number `j` (5 to 962).
- **Also:** the vertical positions ("probability of exploration") of 169 of these dots are an equally spaced ramp of the draw number, `240.473 - 0.2926 * (640 - j)` for `j` = 349 to 640. All 206 dots lie on the same 292-level lattice, every dot on a different level.
- **What the paper says:** the caption describes panel D as "Overall probability of exploration relative to component 1" with "n = 1001 for all analyses", and the Methods describe "1001 online participants". Nothing says the dots are simulated, illustrative or jittered.
- **Limits:** the values are read from vector outlines in a PDF, so there are no printed digits to match exactly, and the scale constants (`501.905`, `11.5403`, `240.473`, `0.2926`) were fitted. Other seeds and shifted streams do not reproduce the dots (observation 5), and 37 dots carry another dot's y level (Not explained).

## Paper

Evan Knep, Xinyuan Yan, Cathy S. Chen, Suma Jacob, David P. Darrow, R. Becket Ebitz, Nicola Grissom, Alexander B. Herman. "Social aloofness is associated with non-social explore-exploit decisions". *Communications Psychology* 3, article 106 (2025). DOI: [10.1038/s44271-025-00278-7](https://doi.org/10.1038/s44271-025-00278-7). Europe PMC: [PMC12263421](https://europepmc.org/article/PMC/PMC12263421).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

Figure 3D is a scatter plot with a regression line, a shaded band and four error bars. The faint grey dots are the individual participants: horizontal axis "component 1", vertical axis the probability of exploration (0 to 1). The caption (Fig. 3) reads: "D Overall probability of exploration relative to component 1. Error bars represent SEM for each bin, shaded areas represent 95% confidence interval for the regression estimate, n = 1001 for all analyses." The Results (section "Social behavior-related questions show highest influence on exploratory strategy") say: "we conducted a correlation analysis for p(explore) and the total score of these four symptoms, finding a strong correlation between the two (rho = −0.130, 95% CI = [−0.1905, −0.0687], p < 0.001) (Fig. 3D)." The Methods (Data collection) say: "1001 online participants were recruited through Prolific".

Data availability: "Data sufficient to replicate the results is available at, in accordance with the approved IRB protocol: https://github.com/evanknep/BAPQ_Explore_Exploit." Code availability: "The R code used to generate figures and statistics reported in this study is publicly available at: https://github.com/evanknep/BAPQ_Explore_Exploit." That repository was not consulted for this reproduction.

The published values are dot centres in PDF points, read by `extract_dots.py` from the open-access PDF of the article (`PMC12263421-fig3d-dots.csv`, 206 rows). A dot is drawn as three concentric outlines; only dots that do not touch another dot are read. Merged outlines (touching dots) are not used.

## Finding

The generating program, in R (the paper says the figures were made with R):

```r
set.seed(42)
z <- rnorm(1001)                      # draw j = 0..1000 is z[j + 1]
x_pt <- 501.905 + 11.5403 * z         # x position (PDF points) of the dot placed at draw j: x_pt[j + 1]
j <- 349:640                          # draws whose dots sit on the y ramp
y_pt <- 240.473 - 0.2926 * (640 - j)  # y position of the dot for draw j: y_pt[j - 348]
cat(length(x_pt), "x positions and", length(y_pt), "y positions generated\n")
```

- **x:** `rnorm(1001)` after `set.seed(42)`, scaled to PDF points. 206 of 206 dots are within 0.0025 pt of `501.905 + 11.5403 * z[j]`; each dot is assigned the nearest draw, with the draw numbers increasing in drawing order. The scale reads as 11.5403 pt per component unit (the tick labels give about 11.61). The four blocks the screen found (draws 366-376, 454-466 and 468-479) are inside these 206 dots (33 of them).
- **y:** of the 179 dots whose draw number lies in 349-640, 169 sit at `240.473 - 0.2926 * (640 - j)`, i.e. level `k = 640 - j` of 292 equally spaced levels (k = 0 to 291; about 289 levels span the axis from 0 to 1.00). The y was not used to find `j`, so it supports the draw assignment independently.
- **Derived values:** none. The constants were fitted to the dots, so this is a match of a two-parameter map, not of printed digits.
- **Disclosure:** the paper does not say the dots are generated.
- **Kit table below (Generator details):** the automatically generated kit holds each block to the precision stored in the PDF (about 10^-7 pt) with a separately fitted map per block, and reports 0 of 43 values reproduced. The match claimed here is looser (0.0025 pt) but uses one fixed map per axis for all 206 dots.

Replay: `python replay.py` (NumPy only; writes `compare.csv`) prints `375 of 375 claimed values reproduced (206 x positions, 169 y positions).` `Rscript replay.R` prints `375 of 375 claimed values reproduced in R.`

## Published vs generated values

Positions in PDF points (page 7), from `compare.csv` (206 rows; x for all, y for the dots on the ramp).

<table>
<tr><th rowspan=2>dot</th><th rowspan=2>draw j</th><th colspan=3>x (pt, component 1)</th><th colspan=3>y (pt, probability of exploration)</th></tr>
<tr><th>published</th><th>generated</th><th>diff</th><th>published</th><th>generated</th><th>diff</th></tr>
<tr><td>13</td><td>353</td><td>491.8433</td><td>491.8427</td><td>6.18e-04</td><td>156.4979</td><td>156.4968</td><td>1.07e-03</td></tr>
<tr><td>14</td><td>354</td><td>496.6725</td><td>496.6727</td><td>-1.47e-04</td><td>156.7910</td><td>156.7894</td><td>1.63e-03</td></tr>
<tr><td>15</td><td>355</td><td>515.6081</td><td>515.6095</td><td>-1.37e-03</td><td>157.0827</td><td>157.0820</td><td>7.00e-04</td></tr>
<tr><td>16</td><td>357</td><td>511.4667</td><td>511.4667</td><td>-1.08e-06</td><td>157.6667</td><td>157.6672</td><td>-5.20e-04</td></tr>
<tr><td>17</td><td>359</td><td>483.7127</td><td>483.7133</td><td>-6.35e-04</td><td>158.2550</td><td>158.2524</td><td>2.64e-03</td></tr>
<tr><td colspan=8>first 5 of the 169 dots on the y ramp</td></tr>
<tr><td>188</td><td>635</td><td>494.2658</td><td>494.2654</td><td>4.08e-04</td><td>239.0095</td><td>239.0100</td><td>-4.80e-04</td></tr>
<tr><td>189</td><td>636</td><td>492.9343</td><td>492.9339</td><td>4.04e-04</td><td>239.3029</td><td>239.3026</td><td>2.50e-04</td></tr>
<tr><td>190</td><td>637</td><td>507.8317</td><td>507.8314</td><td>2.81e-04</td><td>239.5950</td><td>239.5952</td><td>-1.60e-04</td></tr>
<tr><td colspan=8>two of the 10 dots inside draws 349-640 whose y is not their own ramp value (not claimed)</td></tr>
<tr><td>23</td><td>366</td><td>523.7423</td><td>523.7416</td><td>7.51e-04</td><td>185.1704</td><td>160.3006</td><td>2.49e+01</td></tr>
<tr><td>76</td><td>451</td><td>499.0083</td><td>499.0094</td><td>-1.05e-03</td><td>160.3030</td><td>185.1716</td><td>-2.49e+01</td></tr>
</table>
## Figure overlays

Red ring: a published dot the generator reproduces. Black `+`: the generated value (x always; y too for the dots on the y ramp). The pale grey dots without a ring are touching dots that were not read (`python make_overlays.py`).

![Figure 3: 206 of 206 points reproduced](overlays/figure_3_overlay.png)

Figure 3 of Knep et al. 2025 (CC BY 4.0), with markers added.

![Figure 3, close-up: ramp dots](overlays/figure_3_zoom_ramp.png)

Close-up of Figure 3 of Knep et al. 2025 (CC BY 4.0), with markers added.

## Supporting observations (`python checks.py`)

1. **Dots read.** 206 isolated dots; drawn in increasing draw number (5 to 962); 179 have a draw number in 349-640 and 27 lie outside it.
2. **One y lattice.** All 206 y positions lie within 0.0030 pt of `240.473 - 0.2926 * k` with whole k (3 to 291), where a random position would fit in 2.4% of cases. All 206 dots have different k; independent draws of 206 levels from 292 would leave about 148 distinct.
3. **y follows the draw number.** 169 of the 179 dots with a draw number in 349-640 have `k = 640 - j`; the chance level is 2.4% per dot (about 10^-258 for 169 of 179). The 10 others, and all 27 dots outside the range, carry the ramp level of a different draw inside 349-640 (listed in the output). Three pairs exchange their levels (349 and 477, 366 and 451, 382 and 473).
4. **x scale.** The tick labels "0" and "2" are 23.22 pt apart (11.611 pt per unit); the fitted scale 11.5403 is 0.6% lower, and the fitted origin is 0.25 pt from the centre of the "0" label (label centres are only approximate).
5. **Controls.** With the same constants, seed 42 puts a stream value within 0.0025 pt of 100% of the dots; 199 other seeds (0-199) give a mean of 10.8% and a maximum of 18.9%. A shift of 1, 2 or 3 draws either way from the assigned draw matches 0% of the dots. The residual of the x fit has a standard deviation of 0.00098 pt; the mean spacing of the 1001 stream values on the page is 0.079 pt.
6. **Correlation.** The Spearman correlation of the 206 isolated dots is -0.032 (p = 0.65); of the full generated set (z[349..640] against the levels, 292 pairs) -0.037. The paper reports rho = -0.130 for n = 1001. A sample of 206 has a standard error of about 0.07, so the 206 dots neither confirm nor contradict -0.13.

## An earlier version

A PsyArXiv preprint by the same authors, "Explore-exploit behaviors predict broad autism social phenotypes in general population" (2024, [10.31234/osf.io/y8hrp](https://doi.org/10.31234/osf.io/y8hrp)), has a panel D with the same title text and the same "rho=-0.130 , p<0.001" (its Figure 3, page 8). Read by eye from the figure image, that panel shows only binned means with error bars and a regression band, y axis about 0.35 to 0.55, and no individual dots. The published panel has dots over 0 to 1. This comparison was not made by script.

## Not explained

- **How the x positions equal the stream.** The match shows that the dots' x positions equal seed-42 normal draws up to the fitted scale; it does not show why.
- **37 dots with another dot's y level** (10 inside draws 349-640, 27 outside; observation 3), and the ramp itself: why y is an equally spaced sequence of the draw number. No generator was found for the pattern of exchanges.
- **Dots not read.** Touching dots are drawn as merged outlines and were not decomposed, so how many of the 1001 participants are drawn is not known. The error bars, regression line and band were not tested against any generator; their positions are not claimed.
- **Constants.** The four scale constants were fitted to the dots, not derived from the axis. The positions deviate from the fit by up to 0.0024 pt (x) and 0.0030 pt (y).

## Open checks

- Compare with the data and R script in the authors' repository (named in the paper; not consulted here).
- Count the dots in the figure (for example from the original figure file) and compare with n = 1001.
- Check whether the other scatter panels (Figures 1 and 2) contain grey dots with the same construction. The screen reported no other panel.
- Compare the bin means and error bars of panel D with the plotted dots and the preprint's panel.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access PDF figure screen, 2026-11-20).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- R's default `rnorm` uses inversion with two 32-bit Mersenne Twister words per normal, so draw `j` uses stream words 2j and 2j+1 after `set.seed(42)`; `replay.py` ports `set.seed` scrambling, `unif_rand` and the AS241 inverse normal to NumPy. In the rngdetect naming this is `r_mt:normal:even`, seed 42.
- Dot centres are the mean of the centres of three outlines (bounding box centres of 16, 12 and 9-item filled paths). The three centres of one dot differ by up to 0.002 pt, which sets the tolerance (0.0025 pt in x, 0.0035 pt in y).
- The draw number of each dot was chosen as the longest increasing chain of nearest-draw candidates within 0.0025 pt (`extract_dots.py`); `replay.py` then checks every dot against its draw.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC12263421.2/PMC12263421.2.pdf [page 7], x 'p7-fam1' | — (R's generator) | R: `set.seed(42)`, then `rnorm(467, 501.9050561267758, 11.539757110642883)` | 454–466 | 0 of 11 |
| F1B2 | https://pmc-oa-opendata.s3.amazonaws.com/PMC12263421.2/PMC12263421.2.pdf [page 7], x 'p7-fam0' | — (R's generator) | R: `set.seed(42)`, then `rnorm(480, 501.904595207203, 11.540243154186506)` | 468–479 | 0 of 11 |
| F1B3 | https://pmc-oa-opendata.s3.amazonaws.com/PMC12263421.2/PMC12263421.2.pdf [page 7], x 'p7-fam1' | — (R's generator) | R: `set.seed(42)`, then `rnorm(480, 501.90489709016435, 11.54117460882277)` | 468–479 | 0 of 11 |
| F1B4 | https://pmc-oa-opendata.s3.amazonaws.com/PMC12263421.2/PMC12263421.2.pdf [page 7], x 'p7-fam0' | — (R's generator) | R: `set.seed(42)`, then `rnorm(377, 501.90464490449097, 11.540121418173998)` | 366–376 | 0 of 10 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py` and `replay.R`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `PMC12263421-fig3d-dots.csv` | the 206 dot centres read from the PDF, with draw number and y rule |
| `PMC12263421-fig3d-axis-labels.csv` | tick-label positions used for the axis check |
| `extract_dots.py` | reads the dots from the PDF (needs PyMuPDF and the PDF in `sources/`) |
| `replay.py` | regenerates the positions with NumPy only, writes `compare.csv` |
| `replay.R` | the same in base R |
| `checks.py` | supporting observations 1-6 |
| `compare.csv` | published, generated and difference for every claimed value |
| `make_overlays.py`, `overlays/` | draws the markers on Figure 3D of the PDF (needs PyMuPDF, matplotlib and the PDF in `sources/`) |
| `requirements.txt` | `numpy`, `scipy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.R`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py
Rscript replay.R
cd rngdetect_replay_kit && python replay.py && Rscript replay.R
```

**Funding stated** (Acknowledgements). "This work was supported by NIMH R01 MH123661, NIMH P50 MH119569, NIMH R01 MH127607, Discovery Grant RGPIN-2020-05577, Research-Scholar Award Fonds de Recherche du Québec—Santé (295755), and a Jacobs Foundation Research Fellowship. The funders had no role in study design, data collection and analysis, decision to publish or preparation of the manuscript."
