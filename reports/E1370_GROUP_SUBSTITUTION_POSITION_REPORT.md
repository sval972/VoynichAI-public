# E1370 — Same-line substitutions show no clear preference beyond group vocabulary

4 November 2026, cycle 59 block 5. UNRESOLVED. Independent audit passed.

## Plain-language account

Voynich lines contain an excess of words that differ by one glyph. We asked whether the changed glyph is especially likely to be at the beginning or end of those words. For every anchor word, the reference used its actual substitution relatives from the same manuscript group. Relatives that occur on more lines received more weight.

Edge changes were slightly more common than the reference expected, with wide uncertainty. Doubling the odds of an edge change did not improve the score in either view under the preset rule. Doubling the odds of an interior change also missed. This leaves the source of the excess within-line concentration open.

The next cycle should compare a model in which a line shares one word family with a model that redraws the family for each word, while keeping the overall probability of each word the same. That tests clustering directly without assuming where changes occur.

## Frozen comparison

Equal-group means and paired 95% group bootstrap ranges. Scores are bits per informative directed case. Both orientations of each pair are retained and resampled in the same physical group.

| Contrast | ZL | IT |
|---|---:|---:|
| Edge tilt minus baseline | −.046118 [−.156814, .066959] | −.030446 [−.102140, .035613] |
| Interior tilt minus baseline | −.095773 [−.206323, .009769] | −.101935 [−.169129, −.031072] |
| Edge tilt minus interior tilt | +.049655 [−.168341, .273363] | +.071488 [−.070187, .203779] |
| Edge rate minus reference | +.024618 [−.084021, .136751] | +.035067 [−.035203, .101252] |

The 225 ZL and 588 IT informative cases cover 22 and 29 groups. Both support gates passed. There were 213 and 432 additional directed cases whose group alternatives determined the category. The pooled ZL edge-tilt gain was positive (+.017161), while the registered equal-group estimate was negative.

## Verification and scope

The producer indexed masked spellings and counted line prevalence by aggregation. The auditor generated candidate substitutions, verified their positions by direct comparison, and counted prevalence by scanning lines. The auditor also computed likelihood ratios directly from integer edge and interior weights. All 2,257 source identities and four derived TRAIN frame passes are preserved under freeze `1a44d00d7f`.

The comparison conditions on the existence of a one-substitution pair and uses the original group vocabulary, including the line in question. The witnesses are related and the analysis uses adaptive TRAIN. It does not identify copying, affixation, a language or a reading. It falls below the intermediate-breakthrough standard.
