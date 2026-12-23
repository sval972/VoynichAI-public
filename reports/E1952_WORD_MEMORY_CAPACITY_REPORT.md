# E1952 - No independent grammar-and-memory blend meets both rate targets

## In plain language

The grammar predicts too many unfamiliar spellings. Remembering
complete words reduces unfamiliarity but still leaves exact repeats
too rare. We calculated the repeat rate for every possible blend
between those two models, including any improvement that occurs
between the tested endpoints. Then we kept only blends close enough
to the manuscript's unfamiliarity rate.

Every comparison still has too few exact repeats at its best
possible blend. The result holds even when the comparisons can
use different weights and when any one physical group is removed.
A larger search for a weight within this family cannot solve the
two-rate problem. Changing which words the model predicts or how
words on different lines depend on each other remains open.

## Exact capacity result

All rates are per thousand different-line pairs on the same literal
page. The novelty tolerance is ±20 per thousand slots and the
repeat tolerance is ±1. A weight of zero is the grammar alone;
one is the E1951 complete-word memory model.

| Witness and fixed side | Unfamiliarity-compatible weights | Observed repeats | Maximum compatible repeats | Minimum deficit |
|---|---:|---:|---:|---:|
| ZL heads | [.540,1] | 7.476 | 5.445 | 2.031 |
| ZL tails | [.739,1] | 7.476 | 4.728 | 2.747 |
| IT heads | [.350,.941] | 7.555 | 5.884 | 1.671 |
| IT tails | [.432,1] | 7.555 | 5.006 | 2.549 |

All 176 single-group exclusions leave the family short. The
smallest shortage across deletions is 1.523, above the widened
1.000001 criterion. The unrestricted repeat maximum occurs at
full weight in all four panels, and even those maxima are short.
The mixed probabilities were calculated explicitly. This conclusion
does not assume the endpoints bound other quadratic curves.
Frozen outcome WORD_MEMORY_CAPACITY_ALL_PANELS_EXCLUDED.

## Verification and next decision

Freeze f2d370fec083de53de14e3c0fd16730b5584090e.
The 366 page records reproduce all original counts, stock
identities and stored endpoint moments exactly. Each page's
mixed coefficient was accumulated as exact fractions. The
independent polynomial evaluations and all input receipts
agree. Producer and auditor archives are byte-identical.
Local phases took 31.61 and 33.66 seconds below 161 MiB.
Two E008 TRAIN and two compiled DFA passes used and closed.
No raw text, external body, images or protected data accessed.

This rules out the independent interpolations of two fixed
one-slot models at the given manuscript halves and geometry.
Both witnesses use the same manuscript and TRAIN is reused.
The study neither decides a broader dependency family nor
provides a reading, language or certified intermediate
breakthrough. Next supply the actual familiar/unfamiliar
category at each slot while leaving the identity unknown.
That will check whether errors about familiarity can account
for the remaining repeat deficit under the existing
within-category probabilities.
[Protocol](../experiments/E1952_WORD_MEMORY_CAPACITY_PROTOCOL.md) |
Closure.
