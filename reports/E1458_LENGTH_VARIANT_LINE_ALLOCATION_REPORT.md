# E1458 — Small same-line excess for one-sign length variants

4 November 2026, cycle 77 block 4. `SMALL_RESIDUAL`, independent
`AUDIT_PASS`. Frozen in `2ab1434cf8`.

## Plain-language account

We asked whether two words that differ by one added sign
tend to share a line even when they sit apart. We compared
the observed pairs with a shuffle of the page's vocabulary.
Each interior word could move only to a position of the same
length with the same first and last signs. This keeps every
word on its original page and preserves the signs on each
side of every space.

Both transcriptions showed a small excess, about three to
five extra pairs per thousand eligible positions after giving
each manuscript group equal weight. The uncertainty ranges
sit entirely inside the study's preset band of ten per thousand
in either direction. This leaves room for a modest line-level
effect and rules out a larger residual under this comparison
at the registered margin. It leaves the choice of words and
the cause of their association open. Most positions could
never change their hit status under this reference.

## Frozen results

| Witness | Eligible pairs | Observed | Exact expected count | Variable pairs / groups | Equal-group residual per 1,000 [95% interval] | Pooled residual per 1,000 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ZL | 3,414 | 237 | 216.993015 | 308 / 20 | +4.943127 [+2.227350, +8.013069] | +5.860277 |
| IT | 9,688 | 614 | 582.628172 | 1,110 / 33 | +3.198969 [+0.150636, +5.902144] | +3.238215 |

Both witnesses pass the 150-pair/15-group gate. The 98/190
forced hits and 3,008/8,388 forced misses remain in the
denominator. All 40/42 groups with an eligible pair enter the
mean. Both intervals are positive, and both means miss the
registered +10 excess threshold. The small-residual decision
uses the full intervals. It applies to the whole eligible set
under the fixed conditions, which limit how often forms can
move. The group resampling interval measures group variability.

The occurrence-by-occurrence audit agreed with the weighted
type calculation on every line's shape counts and exact
reference numerators and denominators. The owned exhaustive
shuffle verified repeated words and isolation of page faces.
Producer 0.61 seconds, auditor 2.93 seconds. Four derived TRAIN
passes closed. Both views come from the same manuscript and use
literal transcription signs. This is a conditional result on
reused evidence. It falls short of an intermediate breakthrough.

Park the length-variant allocation branch at this resolution.
Next screen whether stretches of words within a line share a
changing spelling or length profile, compared with a persistent
line profile and a model of fixed positional effects. That would
address where a production regime changes. E1190 tested redraw
between linked lines.

[Protocol](../experiments/E1458_LENGTH_VARIANT_LINE_ALLOCATION_PROTOCOL.md) · Closure
