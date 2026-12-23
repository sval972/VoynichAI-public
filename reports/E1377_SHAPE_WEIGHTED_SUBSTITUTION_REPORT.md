# E1377 — Spelling-based weights improve overall word scores

4 November 2026, cycle 61 block 2. UNRESOLVED on the primary persistence test. Independent audit passed.

## Plain-language account

The previous family model chose replacement glyphs uniformly and struggled to predict unfamiliar words. We kept the same way of choosing an edit position and gave higher probability to replacements that the off-fold spelling model rated as more plausible. The comparison separates the effect of those weights on individual word probabilities from the effect of sharing a family across a line.

The new weights improved scores across all words in both transcriptions, even when the model drew words independently. The improvement did not clearly extend to unfamiliar spellings. Sharing a family still gave no reliable advantage on unfamiliar words, and it reduced the score in IT. The primary criterion remained unresolved.

The next candidate moves from editing a whole word to testing whether two fixed edge features behave independently on unfamiliar word cores. The uniform and spelling-weighted family variants are closed.

## Frozen evidence

Equal-group gains and paired 95% bootstrap ranges in bits per literal word.

| Comparison | ZL | IT |
|---|---:|---:|
| Weighted sharing minus weighted redraw, unfamiliar words | −.024371 [−.088096, .051803] | −.101950 [−.145095, −.048765] |
| Change in sharing advantage, unfamiliar words | +.020778 [−.023255, .066342] | −.014559 [−.048983, .024625] |
| Weighted redraw minus uniform redraw, unfamiliar words | −.067941 [−.166329, .019436] | −.011469 [−.101822, .065690] |
| Weighted redraw minus uniform redraw, all words | +.060835 [.032105, .086089] | +.088123 [.065465, .106235] |
| Weighted sharing minus uniform sharing, all words | +.061893 [.034923, .087576] | +.077780 [.061267, .093353] |

Both support gates passed. The comparison retains all 17,676 words and 3,857 unfamiliar slots. The frozen primary decision concerns the first two rows. The overall gains compare against the uniform substitution law and leave the unfamiliar-word result unresolved.

## Verification and limits

The producer evaluated only spelling factors affected by the replacement. The auditor recalculated complete word probabilities for all alternatives, including alternatives absent from the fitting vocabulary. They independently normalized the glyph choices and verified literal incremental scores, word identities and novelty labels. Production took 18.42 seconds and audit 23.61 seconds. Six registered passes are closed under freeze `907623a813`.

The laws use supplied tail counts and related TRAIN transcriptions. They give no verified historical edit operation, language or reading. The result falls below the intermediate-breakthrough standard.
