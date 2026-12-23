# E1376 — The uniform edit family misses on literal unfamiliar words

4 November 2026, cycle 61 block 1. UNRESOLVED. Independent audit passed.

## Plain-language account

The earlier line-family model hid words that were absent from fitting. This study predicts every literal word in the tail of each line, including unfamiliar spellings. The family model can produce a new word by replacing one glyph in a fitting word. A background spelling model gives every nonempty word positive probability. All three rivals give individual words identical overall probabilities.

The shared edit family failed its prediction gate. Its score on unfamiliar words was lower than independent redraw in both transcriptions, with a clear loss in IT and an uncertain result in ZL. It scored above the exact-sharing control on average, but that comparison did not clear the joint rule either.

This version gave every single-glyph replacement the same probability. The earlier projected model used a different kernel as well as a finite word inventory. The next candidate asks whether favoring replacements that fit an off-fold spelling model changes the literal prediction result.

## Frozen results

Equal-group gains and paired 95% group bootstrap ranges, in bits per literal token. Novelty means the literal spelling was absent from all fitting tail words.

| Comparison | ZL | IT |
|---|---:|---:|
| Shared edit minus redraw, all words | −.004415 [−.042106, .045745] | −.024051 [−.042056, −.005774] |
| Shared edit minus redraw, unfamiliar words | −.045149 [−.107907, .020710] | −.087391 [−.137937, −.043416] |
| Shared edit minus exact sharing, all words | +.012745 [−.009470, .040908] | +.015208 [.002579, .029423] |
| Shared edit minus exact sharing, unfamiliar words | +.037362 [−.007561, .092872] | +.016020 [−.004972, .037260] |

Both support gates passed. The study scores 5,000 ZL and 12,676 IT literal words, of which 1,300 and 2,557 are unfamiliar. The known or unfamiliar status of a word enters only the reporting stratum.

## Verification and limits

The producer looked up fitting anchors that could emit each literal spelling. The auditor indexed possible substitution targets from each anchor and independently computed successive predictions. The implementations checked exact probabilities on invented words and agreed on all manuscript line and token records within tolerance. The four TRAIN passes are closed under freeze `4e2bc00f85`.

The laws supply the number of tail slots and use related TRAIN transcriptions. They test an open-vocabulary uniform edit mechanism under a shared family. This constrains that mechanism without separating the effects of the changed kernel and background from the effect of removing the unknown mask. It leaves word meanings and language open and falls below the intermediate-breakthrough standard.
