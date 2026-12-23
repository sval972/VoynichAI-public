# E1401 — Word-length composition at fixed line size

4 November 2026. Cycle 66 block 1. Frozen at `98a878019a`.
Both representations are UNRESOLVED. Independent AUDIT_PASS.

## Plain-language account

Given the number of words and the total number of glyphs in a line, can
knowing its Currier A/B group help predict how that total is divided across
words? A line with three words and nine glyphs could have lengths 3, 3, 3 or
2, 3, 4. We compared forecasts trained on the matching group, both groups
together, and the opposite group. Each forecast was tested on folios kept
out of its fit.

The matching group often beat the opposite group. It did not reliably
beat the forecast trained on both groups across the two transcriptions.
When common glyph combinations were counted as single units, the gain
from knowing the group appeared mainly in predicting the total glyph count.
The two ways of counting units also cover different sets of lines. The
next comparison should fit and score them on the same lines to separate
changes in coverage from changes in the units.

## Evidence

Differences are matching-group minus comparator, in equal-group mean bits
per word. Brackets give the frozen paired group resampling ranges.

| Witness and units | Compared with pooled | Compared with opposite |
|---|---:|---:|
| ZL literal | +.004728 [−.007504, .018366] | +.029099 [.009799, .049036] |
| IT literal | +.016152 [.004102, .033396] | +.037004 [.020334, .061397] |
| ZL grouped | −.003622 [−.013323, .004273] | +.014296 [−.001373, .027830] |
| IT grouped | +.001304 [−.002965, .006357] | +.012912 [.004850, .022788] |

Each representation retained 2,257 line identities. All gates passed.
The literal comparison scored 2,198 lines (647 ZL and 1,551 IT), and the
grouped comparison scored 2,088 (639 ZL and 1,449 IT). Neither met the
joint gain threshold of .01 bits per word over both comparators with
positive lower endpoints, or the full-range criterion for a small
matching-versus-pooled gap.

For grouped units, matching versus pooled gained +.024043 ZL and +.026895
IT bits per word on the joint histogram given word count. The total
glyph count components were +.027665 ZL [.008250, .048258] and +.025591 IT
[.011851, .041259]. These account for nearly all the point gains, with
the conditional terms shown in the table. For literal units, joint
gains were +.004067 ZL and +.017649 IT, with extent components −.000661
and +.001497. The literal conditional point gains were concentrated in
A (+.007837 ZL and +.025777 IT versus −.000246 and +.000512 for B).

## Interpretation and verification

The conditioning removes any shared change in length weights proportional
to a constant raised to the length. Cohort-specific changes of shape can
still affect the forecast. A difference could reflect vocabulary or line
role, and the result does not establish a mechanism or language. This
study does not meet the intermediate-breakthrough standard.

Source-free tests checked normalization, tilt invariance, planted
differences, the decomposition of joint and conditional scores, and
fold isolation. The producer computed probability convolutions. The
auditor independently computed integer coefficients for the normalizers
and compared the resulting line scores and decisions. Both phases used
one sealed derived TRAIN length archive and one pass on the frozen TRAIN
annotation frame. All four passes are closed. The output hashes and
source receipts are in the E1401 exposure and closure record.
