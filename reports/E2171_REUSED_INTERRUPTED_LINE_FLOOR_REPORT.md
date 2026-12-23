# E2171. Interrupted exact spelling returns on previously used pages

## Plain-language summary

The earlier training test found that some words repeated too
often for a model that draws a fresh spelling when word shape
changes. We repeated the test on 17 other groups of manuscript
pages that the project had used before. Each version of the text
kept its original word order. Where the two recordings differed
on a matching line, we calculated how small the excess could get
by choosing either intact version of that line.

One recording, IT, still had a small excess when all eligible word
windows were included. The other, ZL, could not distinguish its
small excess from zero, and the results restricted to one line
were inconclusive. This gives limited support for transfer to
these pages and leaves the cause open. The next test asks whether
an interruption can favor a different word just one symbol away
from the earlier spelling. That would put a more specific limit
on an explanation based on exact copying.

## Frozen comparison and results

Both witnesses had a separate complete Q fit on strict TRAIN
before either E1111 ledger opened. The audit matched fit checks
within 7.8 × 10⁻¹⁶. Compare the exact-word flag with the fresh
conditional probability when the first and third words have
matching width, q and y flags and the intervening word differs
in shape. Every original same-role window contributes to the
denominator. The floor minimizes the residual over intact
matched lines. Each physical group receives equal weight.

| View and scope | Windows | Original returns / exact repeats | Minimum returns / groups with returns | Original excess per 1,000 | Floor per 1,000 and group resampling interval | Frozen floor decision |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| ZL, all | 1,834 | 141 / 14 | 140 / 13 | 1.935 | 1.912 [−1.122, 5.351] | Open |
| IT, all | 4,936 | 372 / 30 | 372 / 17 | 3.299 | 3.293 [0.273, 6.334] | Positive |
| ZL, within line | 857 | 61 / 6 | 61 / 9 | — | — | Insufficient return groups |
| IT, within line | 2,412 | 165 / 15 | 165 / 14 | 1.272 | 1.272 [−1.090, 4.974] | Open |

The IT all-window minimum after dropping any group is 2.505 per
1,000, above the frozen 2 per 1,000 margin. ZL all-window support
passes, but even its ceiling is open. ZL within-line support
requires 10 return groups and has 9. Both views have 54 changed
alignable lines in 13 groups in the full panel. The change set
contains 60 altered word slots, six with a width or marker change.
IT preserves 395 additional unmatched lines. These lines remain
in their original roles.

## Interpretation and audit

Classify the joint result as REUSED_OPEN_OR_MIXED. The positive
IT effect is specific to the all-window scope. The two records
reuse the same manuscript groups with differently complete
transcriptions. The fixed group intervals do not incorporate fit
uncertainty. This result is a bound on the evidence for transport
and meets no intermediate-breakthrough criterion.

Both phases read the three exact sources once, in order strict
E008, E1111 ZL, E1111 IT. Each sealed both TRAIN fits before
either reuse read. The E1111 passes consumed the standing scope
of 17 reused groups and up to the allowed 34 sides, excluding
f57. Independent verification reconciled all custody receipts,
counts, extrema, practical thresholds, group resampling and
deletion checks from emitted results without rereading sources.
Maximum audit difference was 2.3 × 10⁻¹⁵, with 7.85 and 8.44 s
of phase compute. Every precise source pass is consumed and closed.
The group-only output preserves no literal word sequence from the
reused scopes.

[Protocol](../experiments/E2171_REUSED_INTERRUPTED_LINE_FLOOR_PROTOCOL.md) ·
Closure ·
[Preselected TRAIN study](../experiments/20261118_POST_E2171_PRESELECTED_TRAIN.md)
