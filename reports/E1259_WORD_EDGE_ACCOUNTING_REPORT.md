# E1259 — Both near-edge and interior terms contribute to the context score

4 November 2026. Cycle 37 block 5. Freeze `456ddc2bb7`.
`EXACT_EDGE_ACCOUNTING_COMPLETE`, independent `AUDIT_PASS`.

## Plain-language account

The two-glyph context model had a higher average score than the
position-only model in the previous test, with substantial uncertainty.
We split its score into the probability of the glyphs just inside the
word edges and the probability of the remaining interior order once
those glyphs are supplied. This asks whether the score comes entirely
from choosing the near-edge glyphs.

It did not. Both parts contributed positively in both transcriptions.
Even after fixing the second and penultimate glyphs, 36 ZL and 83 IT
words still had a choice of interior ordering. The interior accounted
for about .118 and .099 bits per word on the original denominators.
These are contributions to an existing score, with no new uncertainty
test. The original comparison remains unresolved.

The next question is whether context that tracks distance from the
word's end predicts the remaining ordering better than context that
tracks distance from the start or uses the same rule throughout.

## Frozen accounting

| Measure | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Original evaluated occurrences / groups | 58 / 22 | 146 / 30 |
| Occurrences / classes with multiple near-edge pairs | 24 / 24 | 69 / 67 |
| Occurrences / classes with interior variation at observed pair | 36 / 30 | 83 / 65 |
| Groups with interior variation | 19 | 21 |
| Near-edge contribution, equal-group bits per word | .155110 | .103992 |
| Interior contribution, equal-group bits per word | .117970 | .098573 |
| Original total, equal-group bits per word | .273080 | .202565 |
| Interior point mean within variable subset | .162246 | .233305 |

The two support categories overlap. The factorization uses exact
normalized probabilities. The position law is uniform within every
near-edge bin because its role-specific endpoints and the remaining
glyph multiset are fixed. A singleton bin gives exactly zero interior
gain. Every near-edge and interior ratio multiplies back to its
original likelihood ratio. Both group-weighted and pooled scores
reconcile with E1258.

The producer and auditor selected bins independently and used different
conditional calculations. Their outputs are byte-identical. Both
receipts and hashes were verified. Six derived TRAIN output passes
are closed. The accounting holds the original alternatives and related
transcriptions fixed. It does not establish a reading, a causal
production rule or an intermediate breakthrough.
