# E1378 — Same-word q and y coupling remains unresolved

4 November 2026, cycle 61 block 3. UNRESOLVED. Independent audit passed.

## Plain-language account

Earlier tests asked whether a word ending in `y` changes the chance that the next word begins with `q`. This study asks a different question about the two edges of one word. We gave the models the word's exact core spelling, its position on the line, and whether the previous word ended in `y`. All three models used the same separate probabilities for the two edges. One treated them as independent, while the other two made their joint presence more or less likely.

Neither coupling rule improved prediction on unfamiliar cores under the preset criterion. Independence also missed its win criterion. The comparison establishes no preferred rule for combining these two edges.

The next test can withhold the core itself. It will ask whether a model trained on stripped cores predicts complete words better than the raw spelling model, with both rivals assigning the same probabilities to the edges given the core.

## Frozen results

Equal-group means and paired 95% group ranges, in bits per literal word with an unfamiliar core.

| Contrast | ZL | IT |
|---|---:|---:|
| Positive coupling minus independence | −.002521 [−.008445, .002745] | −.000897 [−.005194, .002993] |
| Negative coupling minus independence | +.000609 [−.004609, .005968] | −.001477 [−.005683, .002548] |
| Positive minus negative coupling | −.003130 [−.014434, .007389] | +.000580 [−.007642, .008657] |

Both support gates passed. ZL and IT contributed 1,125 and 2,192 unfamiliar-core tokens, including 44 and 82 with both markers. There were 91 and 290 short-core exclusions. The all-word secondary comparison also gave small gains or losses. Positive coupling lost .002463 bits per word in IT, with an entirely negative range below the practical margin in absolute size.

## Verification and limits

The second-order spelling baseline gives an exact product law on the four eligible forms. After the first two core glyphs the history is the same with or without the leading marker, so the suffix's baseline probability is unaffected. The producer verified this identity and solved the two tilted laws by bisection. The auditor used independently constructed spelling counts and a quadratic solution. All 17,676 input identities and four TRAIN passes are retained under freeze `a657f8b6f0`.

The core, role and previous-edge indicator are supplied. The result concerns two specific odds tilts on related TRAIN transcriptions and establishes neither a historical affix nor a language or reading. It falls below the intermediate-breakthrough standard.
