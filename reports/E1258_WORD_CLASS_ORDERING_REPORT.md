# E1258 — Two-glyph context has higher point scores, with uncertainty

4 November 2026. Cycle 37 block 4. Freeze `680a64db16`.
Outcome `UNRESOLVED`, independent `AUDIT_PASS`.

## Plain-language account

Earlier tests could rarely use recurrence to distinguish alternative
Voynich spellings. Here we asked whether the order of nearby glyphs
or their position within a word better predicts the recorded form.
Each model compared the same complete alternatives. Every alternative
had the same first and last glyphs, length and adjacent glyph counts.

The model that looks back two glyphs gave higher average scores than
the position-only model in both transcriptions. It also had higher
average scores on alternatives that never occurred in its fitting
folds. The uncertainty ranges for the direct comparison included
zero in both views, so the test leaves the stronger explanation
unresolved. A scoring advantage on this conditional task would not
show how the manuscript generated the supplied transition counts.

Next separate preference for the glyphs immediately inside the two
word edges from preference for interior ordering when those edge
glyphs are fixed. This can show where the two models differ or where
the available spellings leave too little room for comparison.

## Frozen evidence

| Contrast | ZL EVA, bits per word | IT EVA, bits per word |
| --- | ---: | ---: |
| Two-glyph context minus uniform | .2600 [−.2569, .6311] | .3181 [.1302, .5057] |
| Position minus uniform | −.0130 [−.1613, .1309] | .1155 [.0006, .2327] |
| Two-glyph context minus position | .2731 [−.2513, .6749] | .2026 [−.0160, .4190] |

The original support passed with 58 ZL and 146 IT occurrences in
22 and 30 physical groups. The descriptive zero-attestation subset
has 52 ZL and 122 IT occurrences in 22 and 29 groups. Its point
context-minus-position gains are .2946 and .2207 bits per word.
The subset does not replace the primary decision. Model fitting uses
other folds, while the study population remains adaptively reused TRAIN.

The two phases constructed fitting counts by direct exclusion and by
subtraction. They matched normalized rational candidate probabilities
and group effects within rounding tolerance. Both receipts and output
hashes were checked. Four derived TRAIN output-ledger passes are
closed. No original frame or protected input was used, and no
intermediate breakthrough is certified.
