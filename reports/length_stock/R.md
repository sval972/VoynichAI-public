# R · What the matched opportunities can tell us before observing any choices

[Exact calculation](../../tools/length_mass.py) · Every deletion, signed extrema and concentration · 22 December 2026

A site might be in the shorter row once and the longer row elsewhere. Give each literal context equal mass, divide by the number of its occupied metadata cells, then by the number of pairs in the cell. Add the pair weight at its shorter endpoint and subtract at its longer endpoint. Summing these contributions at each site gives a coefficient c, summing to zero across sites. The largest possible contrast is the sum of positive coefficients, attained by setting just those sites to one. Its negative is also attainable. This treats sites as unconstrained binary variables on the frozen graph. Some labels would change strict eligibility under re-parsing.

|Sensitivity|IT|ZL|
|---|---:|---:|
|Possible maximum|.96748|.96169|
|Incident sites with zero net weight|489|190|
|Largest shift if one site flips|.000453|.001370|
|One whole row flips|.00845|.02608|
|One sheet flips|.26317|.23628|
|One gathering flips|.99408|.88881|
|Largest shift on removing one sheet|.46635|.43286|
|Largest shift on removing one gathering|.97136|.86184|
|Effective concentration count, site / row|5759.6 / 664.0|1854.2 / 225.8|
|Sheet / gathering|13.86 / 2.76|14.84 / 2.94|

For any block, flipping all its labels changes the statistic by at most the sum of absolute coefficients in it. Choose opposite initial labels according to the sign of each coefficient to attain this. Effective counts are inverse sums of squared shares of this absolute mass, **not** independent trials. For deletion, rebuild all weights including class and cell denominators. Give absent sites coefficient zero. The sharp change is the positive mass of the new vector minus the old vector taken coordinate by coordinate, by the same zero-sum argument. The largest deletions in both editions are q20-6 and gathering 20. Losing that gathering removes 932/269 classes and 1,313/391 cells. Tiny exhaustive tests include disconnected cells, a repeated site with cancelling roles, row flips and full rebuilding.

## Position imbalance

Weighted shorter minus longer means divided by the square root of mean within-role population variance. Overlap sums minimum masses at each exact value (including reduced rational offsets). The full record also gives the mass of each role on values possible in both.

|Quantity|IT mean pair|ZL mean pair|Standardized difference IT / ZL|Overlap IT / ZL|
|---|---|---|---|---|
|Letters|43.52 / 57.06|43.18 / 56.61|−1.242 / −1.228|.444 / .478|
|From left|20.73 / 28.45|20.74 / 28.27|−.563 / −.560|.781 / .772|
|From right|22.78 / 28.61|22.45 / 28.35|−.414 / −.427|.826 / .795|
|Relative|.477 / .500|.482 / .502|−.098 / −.085|.518 / .395|

A small difference in proportional means can conceal quite different possible positions. Edge habits alone are a rival. A class with three pairs of differences 1, 1, 0 and a second with one difference −1 give +1/4 by pair and −1/6 by class. Use distinct sites or a common shorter site with long labels 0, 0, 1 in the first class.

**Admission itself can encode a choice.** In an invented interior row of nine letters, the rendering “abcd efgh i” passes three tokens and “abcdefgh i” fails. Both supply the same center if the filter is removed. A longer partner can already have three other tokens. With fair independent center cuts the admitted short site is always split and the long site remains fair. Thus the proposed contrast is conditional on a potentially differential filter. The masked inventory cannot tell how often that matters, and cannot identify an effect of the space available to a writer.
