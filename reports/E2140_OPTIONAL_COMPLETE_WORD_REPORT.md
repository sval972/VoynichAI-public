# E2140 — Whole-word predictions leave the optional spaces unresolved

## In plain language

We used lines where two transcriptions recorded the same signs
and offered different possibilities for some spaces. We kept the
shared first word and gave every model the visible signs, the same
candidate spaces and the number kept by IT in each physical group.
The models then had to predict which optional spaces IT kept.
Some models scored all the complete words formed by a choice.
The local model looked at the signs immediately around each space.

None of the models reliably predicted the observed decisions better
than equal odds. The whole-word forecasts also showed no reliable
advantage over the local model. This holds on the full tested set
and the narrower set of lines with multiple optional spaces. It
leaves the question open for these approaches. It does not decide
the physical location of manuscript spaces or establish a reading.

Next test a continuous model whose sign context carries across
spaces. That allows a different kind of prediction across the same
candidate boundaries and uses the same target choices.

## Frozen evidence

**OPEN_OR_MIXED**. The original E2129 correspondence yielded
300 exact same-tape eligible lines with 432 optional spaces.
The shared-first-word requirement excludes 54 of them with
94 optional spaces. No line exceeds the width cap. The resulting
246 lines offer 338 positions in 35 physical groups. The
informative groups contribute 322 positions across 25 groups,
201 kept and 121 omitted. The multi-option companion contributes
145 informative positions in 17 groups. Both supports pass.

Equal-group bits per optional space and paired fixed-fit ranges.
All listed comparisons are open.

| Comparison | All informative | Multi-option |
| --- | --- | --- |
| Documented whole words over local | +0.041 [-0.051, 0.139] | +0.029 [-0.125, 0.204] |
| Documented over fair | +0.030 [-0.152, 0.204] | +0.072 [-0.151, 0.273] |
| Local over fair | -0.011 [-0.151, 0.129] | +0.042 [-0.176, 0.238] |
| Documented over typed two | -0.006 [-0.056, 0.038] | -0.049 [-0.156, 0.036] |
| Learned boundary over documented words | -0.009 [-0.052, 0.035] | +0.031 [-0.055, 0.130] |
| Learned boundary words over fair | +0.021 [-0.154, 0.190] | +0.103 [-0.098, 0.290] |
| Frequency words over fair | +0.044 [-0.137, 0.213] | +0.107 [-0.100, 0.271] |

The main documented gain has deletions [.0092, .0629], below
the .02 rule at its least favorable deletion. The fixed-fit
range crosses zero. The complete word result assesses the
predefined alternatives and the supplied aggregate count.
It neither estimates the overall number of spaces nor provides
confidence about independent publication-quality replication.
The two transcriptions share a manuscript and reuse TRAIN.
No certified intermediate breakthrough.

## Verification and closure

Independent forward and backward path sums, group count
convolutions and exhaustive owned mask cases agree. Both full
invented phase routes and 84 regressions pass. The first
owned producer used a stale receipt alias as it exited.
The original failure remains. Native producer 12.857 s,
auditor 15.126 s, 160,321 decoded bytes, maximum audit delta
9.095e-13. Both original strict/uncertainty-derived E008 TRAIN
passes are consumed and closed. No protected, raw, image,
old result payload or outside access.

[Protocol](../experiments/E2140_OPTIONAL_COMPLETE_WORD_PROTOCOL.md) |
Closure
