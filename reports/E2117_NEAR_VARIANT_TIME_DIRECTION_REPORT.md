# E2117 — No reliable time direction among known near spellings

## In plain language

We found nearby words that differ by exactly one sign
and otherwise match in the tested length and edge flags.
Both words were familiar from other training pages.
For each pair we asked whether the more frequent
spelling came first. Reversible reuse predicts that
the order should be balanced. A process that starts
from a common form and makes a rarer variation can
favor the common form first.

Neither transcription showed a reliable direction.
The shorter-range and same-line comparisons were also
uncertain. The result leaves reversible reuse and
some directed processes open. There were too few
near pairs involving an unfamiliar form in ZL to
justify a similarly supported next comparison at this
scope. We will instead test the recent cut prediction
method on documented changes in a readable manuscript,
holding both original word lengths fixed.

## Frozen result

**OPEN_OR_MIXED.** All four panels meet their support
gates, with intervals that cross zero. FULL pools
relative positions one through six on original literal
page and same-role tapes. Both complete words must be
fitting-known in that role with differing token counts.
Widths, initial q and final y status match. Exactly one
literal sign differs. The same selection holds under
reversal and its common-first sign changes direction.
It is a test of the rendered line order rather than
a reconstruction of the time each word was written.

Equal-group common-first percentage minus 50%, with
2,000 paired physical-group draws and a two-point
point and deletion guard.

| Panel | ZL pairs / groups | ZL effect [range] | IT pairs / groups | IT effect [range] |
| --- | ---: | ---: | ---: | ---: |
| FULL | 303 / 28 | -5.891 [-15.979, 4.268] OPEN | 850 / 42 | 2.108 [-6.037, 10.049] OPEN |
| NEAR | 95 / 25 | -3.604 [-16.352, 8.495] OPEN | 308 / 38 | -0.187 [-9.796, 9.127] OPEN |
| LATER | 208 / 26 | -6.398 [-17.945, 5.618] OPEN | 542 / 37 | -1.269 [-10.917, 8.651] OPEN |
| SAME_LINE | 132 / 25 | -2.127 [-14.318, 10.911] OPEN | 363 / 37 | 4.526 [-5.514, 14.599] OPEN |

In FULL the pooled common-first/rare-first counts are
150/153 and 418/432. Equal groups give the effect
estimates rather than raw pooling. Full deletion
limits are [−7.961,−4.257] and [.940,3.379] points.
Despite some deletion consistency, both full paired
intervals cross zero. Neither fits the practical
equivalence rule.

The source geometry retains 25,407/70,601 original
pair opportunities. Of 382/988 one-sign, same-shape
pairs, 69/119 include a word missing from that
role's fitting vocabulary and 10/19 have tied
counts. All excluded counts and each lag's exact
descriptive counts are kept. Multiple appearances
of a pair remain within its physical-group cluster.
The samples and fitting ranks are from extensively
used TRAIN. Related transcriptions give two readings
of the same manuscript. No historical production
mechanism, language, word meaning or certified
intermediate breakthrough is established.

## Verification and closure

Both an exact reversible state calculation and a
planted directed cycle qualify. Reversing the cycle's
tape preserves every eligibility count and flips every
orientation. The producer independently enumerates
the rolling six predecessors and the auditor enumerates
all six fixed lags in the same original source order.
Full invented tests, receipt and current-output
verification and 84 regressions pass. Native runs
2.585/2.621 s, 71,268 encoded bytes, identical hashes
and exact zero score difference. Both strict E008
passes close. No raw, image, external, historical or
protected access.

[Protocol](../experiments/E2117_NEAR_VARIANT_TIME_DIRECTION_PROTOCOL.md) |
Closure |
[Prior lag result](E2103_RELATIVE_REUSE_LAG_REPORT.md)
