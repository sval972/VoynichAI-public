_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1348 — Pair calibration limits the comparison of one and four recurring spellings

4 November 2026. Cycle 55 block 3. Freeze `bceda95775`.
Outcome `PAIR_CALIBRATION_MISSED`. Independent `AUDIT_PASS`.

## Plain-language account

We tested two ways repeated words might arise. Both models allow a
word to recur across a physical group and allow extra repetition
within a line. One concentrates the line's extra repetition on one
possible spelling. The other spreads it across four. The two models
assign the same probability to a repeat in a pair of slots. They
differ in the chance of seeing three copies of the same word.

Both Voynich readings supplied enough triples. The models learned
from pairs in other groups, and the pooled pair forecasts were
close. When each held-out group had equal weight, the uncertainty
ranges for the pair errors extended beyond the preset tolerance.
The models did not earn a comparison at the next level under
the registered rule. The descriptive triplet scores lean toward
four candidates in ZL and one in IT, with neither mean gain large
enough to clear the practical margin.

The test uses actual word lengths and line opportunities. It does
not show that the writing process picked either number of spellings,
or that a physical group corresponds to a historical production unit.
The pooled fit and group-weighted evaluation answer different
questions. Their difference makes a group-persistence test worth
screening. Ask whether a line concentration residual predicts the
same residual on other lines of the same group after accounting for
word frequencies and lengths. Compare against a fixed nonpersistent
reference before building another anchor-count model. No reading
or intermediate breakthrough was established.

## Frozen evidence

Counts include only equal-length tail opportunities. The triplet
forecasts use each fold's common pair fit. No fitted group or line
mixture probability was clipped.

| Reading | Within-line matched pairs / opportunities | Between-line matched pairs / opportunities | Matched triples / opportunities | ONE predicted triples | FOUR predicted triples |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL | 185 / 3,511 | 4,727 / 114,428 | 10 / 1,893 | 12.357 | 11.487 |
| IT | 510 / 9,380 | 27,315 / 709,818 | 44 / 5,353 | 38.645 | 33.859 |

Equal-group residuals are observed minus predicted matches per
opportunity. The last row is a paired score gain in bits per triple.

| Contrast | ZL mean and central 95% range | IT mean and central 95% range |
| --- | ---: | ---: |
| Within-line pair residual | .000786 [−.013709, .017685] | −.002797 [−.013695, .007856] |
| Between-line pair residual | .000790 [−.010053, .013162] | .006112 [−.002400, .014637] |
| ONE triple residual | −.005584 [−.006961, −.003935] | .002579 [−.004577, .011962] |
| FOUR triple residual | −.005052 [−.006405, −.003421] | .003471 [−.003701, .012867] |
| ONE minus FOUR | −.000672 [−.000828, −.000506] | .000805 [−.000750, .003017] |

The pair tolerance was ±.005 and the triple score margin was .001
bits. All pair ranges exceed the tolerance. The pooled pair errors
have absolute magnitude below .001 in each case, which does not
substitute for the group-weighted calibration rule.

## Verification and closure

All 63 focused checks passed. The audit counted pairs and triples
via combinations, enumerated the label assignments independently,
and reproduced all group counts, scores and resamples. All 2,257
lines remained in the analysis. Triples occurred in 36/42 groups
in ZL/IT. Producer and audit took 4.17 and 6.33 seconds. The numeric
packets total 1,975,120 bytes. Four derived TRAIN passes are closed.
window was unavailable.
