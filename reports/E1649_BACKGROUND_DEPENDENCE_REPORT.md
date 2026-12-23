# E1649 — Freer background spellings still leave too few ii pairs

## Plain-language account

The spelling model gives unfamiliar pieces some probability
by choosing their letters independently. We let those choices
depend on one another in any way, while keeping each letter's
individual chances, the learned piece counts and the width
choices. An exact construction gives the largest possible
number of ii pairs and the smallest number of words with both
i and e, separately.

The ii shortage remains in both readings. The smaller minimum
for words with both signs still exceeds the observed rate in
each reading. In ZL its gap misses the preset margin and its
range crosses zero, so the joint result is unresolved. This
narrowly excludes a background-only repair of the ii rate.
Next test whether piece spelling probabilities depend on
word structure that the original model pooled together.

## Frozen evidence

Rates are per 1,000 retained words, equal physical-group
weight. Gaps are in the direction that obstructs the fitted
family. Ranges describe group resampling of the fixed evidence.

| Target and view | Observed | Original sharp limit | Relaxed sharp limit | Remaining gap [range] |
| --- | ---: | ---: | ---: | ---: |
| ii, ZL EVA | 132.754 | 96.656 | 101.038 | 31.716 [5.472,59.751] |
| ii, IT EVA | 134.703 | 103.578 | 106.358 | 28.345 [4.746,54.650] |
| Both, ZL EVA | 11.256 | 18.912 | 16.033 | 4.777 [−.167,8.942] |
| Both, IT EVA | 7.633 | 20.022 | 18.456 | 10.824 [7.646,13.505] |

ii clears the >5 point and positive-lower rules in both
witnesses. BOTH does not. Neither observed rate lies between
the original and relaxed extremes in either view, so the
declared mixture construction has no witness. The separate
extremes do not assert simultaneous attainment. Overall
single-letter totals stay fixed in this family, and the
expectation limits leave sampling variability and physical
units open. No language, reading or certified breakthrough.

The original E1643 and E1648 rates reconstruct exactly. The
owned qualification preserved a failure caused by numeric zero
converting to floating point, then corrected it before data.
Producer 4.68 s and auditor 17.37 s, below 137 MB. All exact
calculations agree, maximum resample difference 2.132e-14.
Two exact derived TRAIN passes closed. No protected, raw,
image or outside input. See the
[protocol](../experiments/E1649_BACKGROUND_DEPENDENCE_PROTOCOL.md)
and closure.
