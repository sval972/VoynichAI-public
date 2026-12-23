# What can one four-site comparison per sheet detect?

18 December 2026 · **Even 48 independent sheets give only 48.21% power** for the ordinary inclusive one-sided 5% permutation test in this invented example. This is a diagnostic for a thin design. No manuscript layouts, rates, outcomes or real thresholds enter.

In the [two-paragraph example](LOCALITY_ALL_PAIRS_SUPPORT.md), each paragraph supplies one X and one Y on different lines. The same-role position classes pair the X sites and separately the Y sites. Agreement within minus agreement across reduces to

`D = (X₁ − X₂)(Y₁ − Y₂)`.

For independent paragraphs drawing a fair choice of .16 or .68 and then independent bits given the rate, one paragraph has probabilities .244 for 11, .404 for 00, and .176 each for 10 and 01. Positive D requires one 11 and one 00. Negative D requires one 10 and one 01. Thus

* P(+) = 6161/31250, P(−) = 1936/31250 and P(0) = 23153/31250.
* A sheet is informative with probability a = 8097/31250, about 25.91%. Its conditional positive probability is b = 6161/8097. Mean D is .1352.
* Both classes must disagree internally for a nonzero score. Independent uniform swaps within X and Y then give either sign with equal probability. Tied blocks stay zero. With n equally weighted independent sheets and m nonzeros the permutation reference is Binomial(m, 1/2) on the positive count. Its upper tail includes the observed count. The equal-sheet score is (2k−m)/n, retaining zero sheets.

Let h(m) be the smallest positive count with inclusive fair tail ≤1/20, or m+1 if none. Under the alternative m follows Binomial(n,a), then k follows Binomial(m,b). Average the alternative probability k≥h(m) over m. The ordinary test cannot reject with fewer than five nonzeros. As a separate comparison only, spend the unused conditional size by randomizing at h(m)−1, even at m=0 where that is a blind 5% lottery.

| Independent sheets | Inclusive power | With boundary randomization |
|---:|---:|---:|
| 12 | 4.13% | 19.20% |
| 24 | 20.06% | 34.93% |
| 48 | 48.21% | 58.68% |

[Exact calculation](../tools/locality_four_site_power.py) with `python -I -B -S tools/locality_four_site_power.py`. Integer masses and rational comparisons scan every n from zero. The inclusive test first reaches 80% at **95** sheets (79.9106% at 94, 80.3390% at 95). The randomized comparison first reaches it at **83** (79.6821% at 82, 80.1222% at 83). Directly enumerating four site bits, the two preferences and all paired swaps, then products of the resulting orbits through six sheets, reproduced both tests.

Repeated copies tied to the same four choices may only repeat a single sign or zero. Counting them as independent can invalidate the reference. With the same number of genuinely independent, separately permutable blocks on every sheet, equal sheet averages reduce to the pooled block mean and the independent block count replaces n. Unequal numbers give different weights. Shared paragraph rates, reused sites or larger permutation classes require their own law. Forty-eight is an outer physical inventory here, not an estimate of informative sheets, a power bound for other layouts or a reason to change the test.
