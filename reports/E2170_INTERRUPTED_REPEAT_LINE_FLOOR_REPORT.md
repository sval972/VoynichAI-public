# E2170. Exact word returns survive alternate line readings

## Plain-language summary

When two words have the same length and opening and closing
markers, with a differently shaped word between them, the
earlier exact spelling returns more often than predicted by a
fresh draw from a fitted spelling distribution. We tested whether
that excess could disappear if we chose between the two recorded
versions of each matched line. We considered each line as a
whole and found the choices that minimized the excess, keeping
each transcription's original page and word positions. Both
transcriptions still had more exact returns than the reset model
predicted, including when all three words appeared on one line.
This reduces the chance that the result depends on which of these
two recorded spellings we use. It leaves the cause and meaning
open. The next step is to test the same prediction on a separate,
previously exposed set of pages if their recorded geometry supports it.

## Frozen comparison

Use the original E2161 fitting folds and the fixed E2160 fresh
spelling law Q. On the original same-role tape, score a return after
one intervening different shape by its exact-word flag minus the
Q probability conditional on the anchor's shape. Give every
original window a place in the denominator, including nonreturns.
Numbers below are excess exact returns per 1,000 original
windows, averaged over physical groups. A coherent line reading
sets every slot on that line at once. Unmatched and incompatible
lines retain their original recording. Optimize each quantity
separately, so the minimum number of shape returns and the lowest
residual can come from different assignments.

| Base transcription and scope | Original windows | Original returns and exact words | Minimum return opportunities and groups | Original excess | Minimum excess | Minimum excess group resampling interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ZL, all | 4,514 | 315 / 44 | 312 / 35 | 8.551 | 8.493 | 1.154 to 17.881 |
| IT, all | 12,121 | 936 / 129 | 926 / 41 | 7.743 | 7.651 | 4.223 to 11.442 |
| ZL, within line | 2,368 | 161 / 27 | 159 / 29 | 8.382 | 8.271 | 1.201 to 18.230 |
| IT, within line | 6,533 | 507 / 78 | 500 / 38 | 10.784 | 10.608 | 3.738 to 20.630 |

Both minimum residuals exceeded the prespecified margin of two
per 1,000 windows and stayed above it after dropping any one
group. The corresponding lowest deletion values were 4.780 and
6.747 per 1,000. Within-line results also cleared their support
and decision limits. There were 143 changed aligned lines across
30 groups in each base view, including 39 with a width or marker
change. The maximum native frontier was three line choices in
either traversal.

## Interpretation and verification

The fixed conditional reset law predicts zero excess when it
forgets the earlier spelling after a shape change. This test
discriminates against that law for two-step returns in the selected
held TRAIN folds. Dependence, a richer distribution shared by
nearby words, and longer-lived memory remain possible explanations.
The source readings share manuscript pages. Constraints on the
held line choices leave the fitted Q fixed and do not measure
uncertainty about other readings, segmentation or the law learned
from the fitting folds. The outcome supplies a manuscript
constraint and no certified intermediate breakthrough under the
current evaluation.

The producer and auditor each completed one exact strict E008
pass and agreed to within 2.7 × 10⁻¹⁵. An independent output check
rebuilt factor tables, opposite-order bounds and support, and
enumerated a small native page in each view. Producer and auditor
elapsed times were 19.23 and 23.55 seconds. Both source scopes
are consumed and closed. The owned rehearsal's first invented
stock omitted the untyped class required by the inherited fit.
Its failed artifacts are retained with the corrected rehearsals.
No protected data entered this study.

[Frozen protocol](../experiments/E2170_INTERRUPTED_REPEAT_LINE_FLOOR_PROTOCOL.md) ·
Closure
