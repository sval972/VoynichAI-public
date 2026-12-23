# E1281 — The relocation score difference shrinks after matching

## Plain language

The whole-word model had a larger advantage over the short-gap
model in the historical edition than in Voynich. We checked
whether that difference persists when the alternative cuts
have similar difficulty. We matched cases on the lengths of
the two words, in their original order, and on the short-gap
model's preference for the recorded cut. This retained 841
Voynich cases, about half of the original comparisons.

After matching, the historical advantage over Voynich fell
to about 0.01 bits in each reading. Both uncertainty ranges
fit inside the preset similarity margin. The larger difference
seen before matching should therefore carry little weight as
evidence of different writing mechanisms in these cases.
The comparisons left out still differ, and the models were
trained using different amounts of data and written units.

## Frozen evidence

Freeze `fe8ab68189`. `SIMILAR_AT_MARGIN`, independent
`AUDIT_PASS`. All 1,646 native and 23,941 historical pairs
per reading were checked against their saved cuts and odds.
The common support comprises 142 cells, 841 native pairs
across all 41 physical groups, 6,467 FAC pairs and 7,839
DIPL pairs, with all 123 page events in both historical
readings. The retained shares of the original group-weighted
mass are .59817, .28387 and .33560 respectively.

| WORD-minus-LOCAL contrast, bits | FAC | DIPL |
| --- | ---: | ---: |
| Historical, all original cases | .15302 | .17275 |
| Historical, shared cells with own weights | .03245 | .02528 |
| Historical, shared cells with native weights | .02234 | .02182 |
| Native, shared cells with native weights | .01259 | .01259 |
| Standardized historical minus native | +.00975 | +.00923 |
| 95% group-weight range | [−.00290, +.02488] | [−.00351, +.02474] |

The unrestricted native mean was .03151 bits. Both standardized
ranges lie within ±.05. The paired historical uncertainty draws
use the same weights for FAC and DIPL pages. Matching selects
common support using ordered lengths and LOCAL scores only.
This is a conditional comparison, with no claim that matching
explains the entire unrestricted difference or identifies a
causal mechanism. Remaining differences in units, sample
construction and fitting volumes matter. No physical spacing
or language inference and no intermediate breakthrough follows.

Four owned checks and both actual metadata preflights passed.
Four exact numeric result passes closed. Producer 3.67 seconds,
auditor 2.07. Close the fixed relocation comparison. The next
candidate tests a different production uncertainty, whether a
word's repeated appearance within a line increases its future
probability compared with appearing once, at the same overall
probability of reusing a prior type. Check E1133, E1159 and
E1209–E1211 before registration. See
[protocol](../experiments/E1281_MATCHED_RELOCATION_DIFFICULTY_PROTOCOL.md)
and closure.
