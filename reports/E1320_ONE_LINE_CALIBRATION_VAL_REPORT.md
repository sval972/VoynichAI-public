# E1320 — One-line calibration has positive estimates on reused validation

4 November 2026. Cycle 49 block 5. Freeze `e83b3f96bc`.
Outcome `UNRESOLVED`. Independent `AUDIT_PASS`.

## Plain-language account

We tested whether the spelling of one fixed line helps group
leaves for predicting their remaining lines. Every model
received all noninitial word lengths and the same calibration
line for each leaf. One grouped leaves by length alone. The
other also used the calibration spelling to choose the group.
The calibration lines were excluded from the score.

The calibration rule gained .326 bits per word in ZL and
.276 in IT on the reused validation leaves. In both views
the uncertainty range extended slightly below zero, so the
test fell short of the frozen requirement. The audit reproduced
the scores. Some assigned folds have very few leaves, and a
fold with one leaf gives the same prediction under both
grouping rules. The result leaves transport unresolved even
though the point estimates favor calibration.

The two transcriptions are related and these validation leaves
have previous exposure. The test meets no intermediate-breakthrough
standard. Keep the conditional calibration result separate
from the origin of the two spelling profiles. The next candidate
asks whether their context advantage remains after supplying
word lengths, using the fixed sign-frequency rival.

## Frozen evidence

| EVA view | Reused leaf groups | Calibration lines | Scored lines | Scored words | Reassigned groups |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL | 17 | 17 | 290 | 1,906 | 9 |
| IT | 17 | 17 | 685 | 5,006 | 7 |

| Contrast, bits per scored word | ZL mean [95% range] | IT mean [95% range] |
| --- | ---: | ---: |
| ANCHOR minus LENGTH | +.32604 [−.00492, +.42530] | +.27617 [−.00369, +.31301] |

Both views passed support. The lower bounds missed the joint
rule. For interpretation only, the saved results show positive
point gains in three ZL folds and four IT folds. The other
folds have identical group partitions under both rules.
131 ZL and 80 IT resamples had nonpositive gain out of 2,000
per view. These checks do not change the registered rule.

Twenty-six owned checks and both preflights passed. Producer
30.30 seconds, auditor 15.86 seconds. Output digests differ
because the numerical paths use separate arithmetic. The
audit compared the complete scalar outputs within tolerance,
including all anchors and resamples. Four reused VAL ledger
and two TRAIN bundle passes closed. See [the protocol](../experiments/E1320_ONE_LINE_CALIBRATION_VAL_PROTOCOL.md)
and the exposure and closure record.
