# Hidden spelling direction predicts disjoint words in FSG, with an unresolved result in EVA

## Plain-language account

In the previous study the model knew it was comparing one Currier A passage with one B passage. We concealed the labels and included pairs of leaves with the same style. One set of word frames gave clues about the direction of the difference. A second set, sharing no whole words with the first, tested whether that direction predicted new sign allocations. We supplied the exact totals of the offered signs and counted each token at one position per group comparison.

In FSG, evidence from the first set improved prediction on the second by **.033 bits per informative table** over a model allowed to choose a fresh direction for the second set. It also beat independent frame directions by .077 and the no-style preference by .128 bits. All three passed the frozen omission and uncertainty criteria. The same-section FSG comparison lost to each reference. Neither EVA reading passed the pooled prediction criterion. The predeclared gate for a reused-validation transport is closed.

| Reading | Eligible leaf pairs | Informative challenge tables | Gain over a fresh direction | Forced A/B orientation on opposite pairs | Balanced same-versus-opposite accuracy |
|---|---:|---:|---:|---:|---:|
| ZL | 37 | 227 | .021 bits | 77.8% | 59.1% |
| IT | 117 | 1,120 | .011 bits | 72.6% | 53.5% |
| FSG | 174 | 1,738 | .033 bits | 86.7% | 63.0% |

The FSG balanced accuracy had a 95% fixed-score group range from 47.9% to 76.2%. Its predeclared lower bound had to exceed 50%. Guessing the direction when one A and one B are guaranteed is easier than recognizing whether the two passages have different styles in the first place. No reading passed the full label-identification criterion. Same-section EVA had insufficient support. These are dependent training transcriptions. No protected archive was opened.

## Verification and next question

The auditor checked normalized probabilities by a second recurrence for exact count allocations. All ten derived inputs across the two phases and the fold checkpoints matched. Summary SHA256 5efe7632abdcf0e66baefd6b76717b79194a39955b5a7a608ed3187a09eb6be7. Freeze 229d48f5f487fda1230f86b2ad3f6ae77acc86d8. [Protocol](../experiments/E2280_CURRIER_HIDDEN_DIRECTION.md)

Next ask whether the styles differ in how signs combine **after every positional sign count has been balanced**. Use four real, equal-length word types whose two possible pairings give each style exactly the same signs at every position. A common full-word vocabulary with any set of style-specific single-position preferences must give those two assignments equal odds under independent word draws. External-leaf forecasts can test that prediction directly. This changes the explanation under test, independently of the parked validation route.
