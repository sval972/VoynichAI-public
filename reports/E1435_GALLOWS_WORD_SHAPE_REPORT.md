# Matching word shape reduces the wrapped gallows advantage

4 November 2026. Cycle 72 block 5. E1435 frozen at `213b1d8a8f`.
PERSISTENT, AUDIT_PASS.

## Plain-language account

The preceding study found that a model learned from wrapped gallows
predicts nearby characters much better than a model that combines
patterns from standalone benches and gallows. We asked whether
that difference comes from where the forms occur inside words. The
new comparison used only cases where all three forms had enough
training examples of the same word length and at the same offset
inside the word. We scored the earlier and new models on those
same cases so that the comparison uses the same targets.

Exact matching substantially reduced the wrapped model's lead in
both transcriptions. It still predicted nearby characters better
than the component model and a general model that knew length and
position. The reduction includes changes to how much training data
are available and how the models estimate rare patterns. A next
candidate can test whether repeated word patterns account for the
remaining advantage.

## Observations

Group-weighted bits per scored side with paired 95% resampling
intervals. Both the original and matched scores use the retained
opportunities only.

| Contrast | ZL | IT |
|---|---:|---:|
| Original wrapped minus composition | 2.492 [1.725, 3.170] | 2.830 [2.324, 3.346] |
| Matched wrapped minus composition | .419 [.148, .656] | .593 [.355, .834] |
| Matched wrapped minus matched background | .472 [.314, .605] | .661 [.540, .777] |
| Original gap minus matched gap | 2.073 [1.479, 2.646] | 2.238 [1.809, 2.639] |

| Witness | Retained left (groups) | Retained right (groups) | Retained total |
|---|---:|---:|---:|
| ZL | 154 / 218 (28) | 178 / 294 (32) | 332 / 512 |
| IT | 367 / 488 (33) | 472 / 681 (40) | 839 / 1,169 |

The audit verified all 1,681 original target identities and parser
exclusions, exact matching support, and all 1,171 retained side
scores with the alternate parser and rational probability path.
Six exact TRAIN-derived passes closed.

## Inference and next decision

For the retained cases, differences in length and within-word
offset cannot account for the full predictive advantage of the
specified wrapped context model. The smaller matched gap is
consistent with a contribution from placement, but the design does
not isolate the contribution because sample sizes and the smoothing
background also change. Cases without sufficient common support
remain outside the estimate.

The result is a discrimination between defined probability models.
Both transcriptions represent the same manuscript and the study
uses previously examined TRAIN folios. It falls below the
intermediate breakthrough standard. It supplies no physical glyph
segmentation, language assignment or reading. Close this exact
scope. At the six-block review, consider separating recurring word
frames from reusable context by disallowing matching normalized
frames between fitting and scoring.
