# E1196 — The matched stable-letter score retains about a fifth of the gain

## Plain language

The earlier model comparison found a predictive benefit from treating two
previous glyphs jointly. A stricter representation check scored only twelve
letters that never occur inside a compound. We used the original saved fits
to see how much of their gain that narrower score retains. For each prediction
we separated choosing the correct set of letters from choosing the particular
glyph within that set.

The narrower score retains 23.7% of the original pooled gain in ZL and 21.0%
in IT. Much of the omitted gain comes from predicting whether a stable letter
comes next after a history containing another sign. This tells us what the
narrower test removed. It leaves open whether the effect depends on the use of
compound signs, because the excluded set also contains single typed letters.
The next comparison can test that distinction directly.

## Results and audit

Freeze `fcad00c2fe`. The table gives signed pooled gains in bits. Stable context
means both previous glyphs belong to E1195's twelve-glyph alphabet U.

| Context and observed output | ZL events | ZL membership | ZL identity | IT events | IT membership | IT identity |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Stable context, stable output | 4,977 | 154.09 | 264.66 | 11,538 | 157.06 | 273.11 |
| Stable context, other output | 1,241 | 104.69 | 80.63 | 2,718 | 98.85 | 87.15 |
| Other context, stable output | 6,268 | 314.71 | 206.33 | 14,274 | 399.81 | 250.56 |
| Other context, other output | 528 | −124.83 | 118.24 | 1,263 | −155.09 | 189.06 |

The original gains sum to 1,118.51 ZL and 1,300.50 IT bits, or .0490749 and
.0244603 per all tail glyphs. The retained identity terms divided by their
matched event counts agree with E1195's **grouped pooled** gains. E1195's
equal-leaf endpoint is a different aggregation. These aggregate counts cannot
recover leaf uncertainty. They also provide no effect estimate for another
segmentation. There was no refit or new manuscript or VAL access.

Outcome `MAJORITY_OUTSIDE_RETAINED_TERM`. The audit separately evaluated each
class and conditional glyph factor and checked the sum against the archived
score in every fold. Seven source-free checks passed. All four numeric archive
passes are closed. See [the protocol](../experiments/E1196_INTERIOR_GAIN_DECOMPOSITION_PROTOCOL.md),
fold results and
exposure closure.
