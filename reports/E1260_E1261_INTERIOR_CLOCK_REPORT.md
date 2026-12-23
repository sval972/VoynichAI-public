# E1260 and E1261 — The saved fixed-edge interior comparison is unresolved

4 November 2026. Cycle 38 blocks 1–2. E1260 freeze `9fb9d4211c`.
Original producer receipt failure. E1261 freeze `0485608227`,
`NUMERIC_PASS` on the preserved output.

## Plain-language account

We asked whether counting from a word's end helps predict its interior
ordering after fixing the first two and last two glyphs and all adjacent
glyph counts. The saved results favor counting from the start over the
end in ZL and give a small advantage to counting from the end in IT.
Neither clock beat the position-pooled rule under the frozen criterion.
Every range included zero, so the comparison remains unresolved.

The producer wrote its result file, then failed when it tried to include
a leftover field from an earlier study in the completion receipt. The
source auditor was never run. A separate check recalculated the scores
and resampling ranges from the saved normalized probabilities. It
verified the arithmetic, while the original source audit remains retired.

Next consider a different prediction: whether the previous word helps
predict interior order even when the current word's edges and adjacent
glyph counts are supplied. That would test carry across a word boundary.

## Saved results

| Contrast | ZL EVA, bits per word | IT EVA, bits per word |
| --- | ---: | ---: |
| End minus start | −.19084 [−.50794, .09859] | .04294 [−.43361, .59878] |
| End minus pooled | −.23176 [−.63529, .20076] | −.08875 [−.31359, .14061] |
| Start minus pooled | −.04092 [−.32321, .30422] | −.13168 [−.53121, .17397] |

The saved support passed with 36 ZL and 83 IT words, 30 and 65 classes,
and 19 and 21 physical groups. E1261 reconciled the saved word and
group counts against its ledger and the independent E1259 aggregate.
It checked normalized probabilities, every scored row and the seeded
group resampling. It did not reconstruct candidate forms, fit counts,
or the original clock features from the source ledgers.

E1260 consumed two exact TRAIN output passes. Both unused auditor
passes were retired at the original failure. E1261 consumed one
separate saved-output pass. The code, failure receipt, saved result
and pass closures remain preserved. The entry-point fixture tested
analysis and JSON transport but omitted the completion-receipt path.
Future qualification should exercise the same receipt construction
used by the real phase. No reading or intermediate breakthrough is
certified.
