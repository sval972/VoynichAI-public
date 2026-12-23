# E1359 — Glyph length accounts for most of the word-budget gain

4 November 2026, cycle 57 block 4. EXTENT_DOMINANT. Independent audit passed.

## Plain-language account

An earlier test found that a line model with a budget for space-delimited words predicted complete manuscript lines better than a model with a budget for glyphs. We asked where that improvement came from. The two models use the same probabilities for spellings and space positions once the total glyph and word counts are fixed, so their score difference can be separated into a prediction of total glyphs and a prediction of word count at that glyph length.

Nearly all the gain came from predicting the distribution of total glyphs per line. The improvement from predicting word count at that length was small and uncertain in both transcriptions. This changes how to interpret the earlier model win. The next question is whether line lengths can also explain the tendency for lines in the same manuscript group to share similar word counts.

## Results

Equal-group mean and paired 95% group bootstrap ranges, in bits per line favoring WORD over GLYPH.

| Contribution | ZL | IT |
|---|---:|---:|
| Complete line | +.169966 [.084328, .228639] | +.174899 [.107928, .224692] |
| Word count given glyph length | +.003453 [−.021036, .031518] | +.009774 [−.012980, .029313] |
| Marginal glyph length | +.166514 [.094634, .213846] | +.165124 [.112588, .203926] |
| Marginal minus conditional | +.163061 [.094292, .216317] | +.155350 [.108381, .190855] |

The length term accounts for about 98% and 94% of the joint mean in ZL and IT. Both views clear the frozen extent-dominance rule. The conditional ranges allow either sign. Paired draws use the same groups across all four contrasts, and the complete-line interval differs slightly from E1128 because E1359 uses its own frozen bootstrap seeds.

## Verification and scope

The chain rule leaves two terms because each budget multiplies the same base probability by a function of its own count. For any given glyph length, the glyph budget multiplier cancels from the conditional word-count law. E1358's WORD minus CONTINUOUS log ratio is therefore the exact conditional WORD minus GLYPH term.

The producer used the E1128 archived group contrast and E1358's conditional line scores. The auditor subtracted the archived model losses and independently recomputed the conditional ratios from the E1358 auditor curves. Both checked the 682 ZL and 1,575 IT source indices against the fold packets, as well as per-group line totals, glyph totals and group membership. All 43 ZL and 45 IT groups and their separate scores are retained. All 26 registered numeric passes are closed. The freeze is `8bf0b16813`. No new model fits or manuscript exposures were needed.

The two transcriptions are related views of the same manuscript, and these TRAIN lines were used in both antecedent studies. The audit verifies the score attribution. The cause of the length distribution, the E1129 group-dependence mechanism, language and decipherment remain unresolved. This is a diagnostic result below the intermediate-breakthrough standard.
