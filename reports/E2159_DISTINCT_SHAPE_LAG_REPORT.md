# E2159 — Distinct words of one shape leave both retention directions open

## In plain language

We looked at each anchor word and the next four
words of the same role on its page. A hit meant a
different spelling with the same typed width and
opening-q and ending-y flags. Under exact copying,
hits of this kind can only come from fresh draws.
They should become more likely farther from the
anchor. A rule that keeps shape and redraws the
spelling can give the opposite pattern.

Both transcriptions show more such hits nearby
at their point estimates. The measurements still
allow the opposite direction. All companion
comparisons remain open. Next test a concrete
mechanism containing both exact and shape reuse
at the same complete spelling probabilities.
Fit the two strengths on separate groups and test
their joint predictions on held groups.

## Frozen evidence

**OPEN_OR_MIXED**. All gates pass, with 4,118 ZL
and 11,632 IT anchors in 41/43 active physical
groups. Full joint shape has 998/2,926 anchors
varying across lags. Every lag uses the identical
anchor set within its panel. Rates are percentages at
equal group weights, and near-minus-far differences
are percentage points. Near is lag one and far
averages lags two through four.

| Panel | Anchors / groups | Distinct hit rates at lags 1–4 | Near minus far [range] |
| --- | --- | --- | --- |
| ZL JOINT_SHAPE | 4118 / 41 | 8.94 / 7.18 / 6.97 / 7.37 | +1.76 [−0.37, +3.93], OPEN |
| ZL WIDTH | 4118 / 41 | 17.88 / 15.19 / 16.58 / 15.76 | +2.03 [−0.35, +4.64], OPEN |
| ZL MARKERS | 4118 / 41 | 42.87 / 45.90 / 40.51 / 42.15 | +0.02 [−4.50, +4.48], OPEN |
| ZL SAME_LINE | 1335 / 36 | 7.72 / 8.30 / 7.33 / 3.61 | +1.31 [−4.02, +5.94], OPEN |
| IT JOINT_SHAPE | 11632 / 43 | 8.05 / 7.87 / 7.08 / 7.75 | +0.49 [−0.58, +1.61], OPEN |
| IT WIDTH | 11632 / 43 | 17.43 / 17.06 / 16.65 / 17.33 | +0.42 [−1.15, +2.44], OPEN |
| IT MARKERS | 11632 / 43 | 43.17 / 43.52 / 42.62 / 42.87 | +0.16 [−1.75, +2.13], OPEN |
| IT SAME_LINE | 3913 / 42 | 8.06 / 6.85 / 5.33 / 8.31 | +1.24 [−1.13, +3.96], OPEN |

Joint shape's exact-repeat companions are +0.27
and +0.23 points, both OPEN. Total shape effects
are +2.03 and +0.71 points, both OPEN. The signed
distinct, exact and total shape effects add exactly
within each group. The main ZL deletion floor
clears the practical margin while the group range
crosses zero. The IT deletion floor is below the
margin and its range also crosses zero.

The competing predictions allow arbitrary fixed
per-anchor fresh laws and nonnegative rates,
including common mixtures over each anchor's four
predictions. The test does not cover every way of
copying, changing spellings or carrying context.
Related adaptive TRAIN views and fixed-score
ranges limit independence. No historical mechanism,
language, meaning or certified intermediate
breakthrough.

## Reproduction and closure

Freeze `a47a135c2db52cc80e0caf757458d9c347be4836`. Both exact strict E008 passes
consume and close. Producer 2.253 s, auditor
2.591 s, peak 106,860,544 bytes, decoded output
201,910 bytes. Both archives are byte-identical.
Exact rational tests show the opposing signs at
varying retention rates. Both planted signs in
full invented data, nested event accounting,
independent word/shape masks and output checks,
dispatch and 84 regression tests pass. No prior
body, raw, protected, image, historical or outside
source enters the study.

[Protocol](../experiments/E2159_DISTINCT_SHAPE_LAG_PROTOCOL.md) |
Closure
