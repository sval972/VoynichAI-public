# E1807 — Recorded spelling choices cannot erase the TRAIN edit surplus

## In plain language

Two transcriptions sometimes give different spellings at
the same matched position. We kept 71 such disagreements
alongside agreed words and tested cross-line spelling
relationships. The copy-only model could choose whichever
recorded readings helped it most for each pair. That even
allowed the same word to take different readings in
different pairs.

The edit surplus still exceeded the required margin
under both reference fits and after removing any one
physical group. Any consistent selection of these
recorded spellings must therefore retain the surplus
under the specified model. The study holds alignment
and word roles fixed. Next give the model the two
recorded segmentations of whole line tails as well.

## Frozen evidence

**ROBUST_RECORDED_WITNESS_EDIT_EXCESS**, **AUDIT_PASS**.
Among 679 strict common lines, 3,579 familiar aligned
slots qualify, including 71 disagreements in 24 groups.
The paired comparison has 70,885 opportunities in 41
physical groups, with 2,285 touching disagreement.
There are 4,833 pairs that must be one edit apart, 1,696
that must be exact, 208 that can be one edit or other,
and 103 that can be exact or one edit. The remaining
64,045 are always other.

| Fixed reference | Worst-case mean | Group range | Every deletion range |
| --- | ---: | ---: | ---: |
| ZL EVA | +.038383 | [+.015985,+.067459] | [+.027826,+.040380] |
| IT EVA | +.028553 | [+.006102,+.058387] | [+.017946,+.030641] |

The score is one-edit incidence adjusted for exact
incidence at the fixed independent probabilities.
Any amount of exact copying leaves its expectation zero,
even when exposure is free in each cell. Both conservative
lower bounds exceed .005 throughout. The two transcriptions
supply related readings, with no independent confirmation.
Unmatched slots, changed roles and unrecorded readings are
outside this result. The fitted word laws remain fixed.

Freeze `d869a471ef5ae66375ffcfa0145cfbb0770e8a3c`. Both
exact E008 derived TRAIN passes closed. Producer 12.35 s,
auditor 14.56 s, under 100 MB. Maximum delta 1.39e−17.
[Protocol](../experiments/E1807_ALIGNED_DISAGREEMENT_COPY_BOUND_PROTOCOL.md)
and closure.
