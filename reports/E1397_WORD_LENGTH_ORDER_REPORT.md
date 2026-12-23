# E1397 — Neighboring word lengths show a small residual within line halves

Cycle 65 block 2. `SMALL_RESIDUAL` in literal and grouped units.
Independent audit passed.

## Plain-language account

We asked whether neighboring words are unusually similar or different in
length. We left the first, second and last words out, then split the remaining
positions into an early and late half. The comparison shuffled word lengths
within each half. That preserves the lengths available on the line and
allows the two halves to favor different lengths.

Neighbors were a little closer in length than the shuffle predicted. In both
transcriptions and both counting conventions, the uncertainty range stayed
within the preset margin for a small effect. That limits how much a simple
smoothing or alternation rule can explain on this measure. A next study can
ask whether ordered triples carry structure when the actual counts of all
adjacent length pairs are already supplied.

## Frozen evidence

Positive values mean actual neighbors are closer than the reference. Units
are glyph-length differences per scored edge with equal group weights.
Each view and representation passed the support gate.

| View and units | Edges / groups | Whole interior reference [range] | Within-half reference [range] |
| --- | ---: | ---: | ---: |
| ZL literal | 2,368 / 40 | +.069027 [-.038226, .178418] | +.033957 [-.015745, .078822] |
| IT literal | 6,533 / 43 | +.115156 [.046149, .191294] | +.059049 [.030174, .090954] |
| ZL grouped | 2,332 / 40 | +.071157 [-.019141, .169731] | +.029430 [-.015834, .072679] |
| IT grouped | 6,050 / 43 | +.101561 [.031419, .180656] | +.039705 [.006429, .076413] |

All within-half ranges lie inside the registered [-.15,.15] margin. The
point contributions from accounting for early and late inventories are
.035070 and .056108 in literal units, and .041727 and .061855 in grouped
units. Their ranges cross zero. This comparison concerns absolute length
differences inside the defined line halves. It leaves other aspects of
order and the physical or linguistic origin of lengths open. It falls short
of an intermediate breakthrough.

## Verification and closure

The producer calculated pair distances directly, and the auditor used a
sorted prefix sum. Both checked the expectation on exhaustive labeled
permutations and reproduced the exact partition between the two references.
All 2,257 line identities remain, including zero-edge lines and grouped-unit
exclusions. Four derived TRAIN passes closed under `6b3e662500`.
