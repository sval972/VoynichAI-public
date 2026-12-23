_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1606 — Separate position preferences outperform the tested pairing rules

## Plain-language account

We kept the rest of each word fixed and compared two ways to place
its second and penultimate signs. Every forecast knew the two signs
and their possible positions. The simplest used separate preferences
for each position. Two alternatives also used a learned preference
for the pair, either from other word shapes or from the same shape.

The simpler forecast beat both pairing rules in both transcriptions.
It also beat them when neither possible complete spelling had appeared
in fitting. This narrows how the two tested pairing rules can explain
the recorded orientation. It leaves other kinds of dependence open.

The separate-position forecast still used the full masked word shape
to estimate each sign's probability. A next test can ask how much
that distant information matters, compared with the immediate
neighbors of each sign. These are transcription-sign predictions,
without a reading or translation.

## Frozen results and verification

`INDEPENDENT_INTERNAL_SIGN_ORIENTATION_FAVORED`, `AUDIT_PASS`, freeze
`48faf9b610f14eb414d21d13fb28acc1a4f09265`. Group-balanced log2 gain
per binary orientation, with fixed-data group resampling ranges.

| Witness and cohort | Independent minus Shared | Independent minus Template |
|---|---:|---:|
| ZL, all | +.114702 [.081093, .151130] | +.122936 [.086007, .161421] |
| IT, all | +.092931 [.066982, .120999] | +.106497 [.076506, .140206] |
| ZL, both words unfamiliar | +.242823 [.156492, .329202] | +.281766 [.186843, .374694] |
| IT, both words unfamiliar | +.212423 [.151881, .281789] | +.250434 [.177876, .336147] |

All 682/1,575 strict lines retained. Both support gates pass. There
are 3,135/7,539 eligible orientations across 43/45 groups and
1,031/2,045 where both complete alternatives are absent from fitting,
also across 43/45 groups. Words whose two signs are identical and
short words remain recorded as coverage. The original and swapped
orientations get exact normalized probabilities.

This is a comparison of two particular paired-association estimates
with a strong marginal baseline. It does not establish independence
of signs, unrestricted word generation, original glyph units, language
or a certified intermediate breakthrough. The baseline has access
to the complete masked template and both sign identities.

All exact probabilities and source identities agree. Maximum
resampling difference 1.388e-16. Runtime 4.411 and 4.594 seconds,
peak working set below 141 MB. Two exact TRAIN passes consumed and
