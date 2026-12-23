# E2023 — The extent of the line-opening spelling difference remains open

## In plain language

Earlier work found an unusual spelling pattern in the
first two signs of the first word after a recorded
line break. We asked whether that pattern extends to
the rest of the word. We matched first and interior
words on the same line using both ways of counting
their full lengths. A held model then tried to identify
the opening word from either its first two signs or
the remaining spelling.

The conservative ZL reading supplied 79 matched starts,
below the required 100. In IT, the remaining spelling
did not reliably identify the start. The evidence is too
uncertain to treat its score as equivalent to chance.
The first two canonical units do identify starts above
the baseline. The typed-character interval reaches zero.
The role-local spelling restriction remains open here.

## Frozen evidence

| Witness | Linked starts | Width-matched starts / groups | Matched first/interior comparisons |
|---|---:|---:|---:|
| ZL EVA | 226 | 79 / 28 | 112 |
| IT EVA | 1,213 | 461 / 41 | 646 |

Both maps use exactly the same candidate slots. Three ZL
and 50 IT starts are too short in at least one map. Another
144 ZL and 702 IT starts have no matching original interior
word on their line. These dispositions remain in the record.

Only IT meets the frozen coverage gate. Gains in bits
per pair over equal assignment are weighted by line and
physical group.

| IT units | Leading two signs [group interval] | Retained spelling [group interval] |
|---|---:|---:|
| Typed | +.1634 [−.0099,+.3020] | +.0734 [−.0542,+.1995] |
| Canonical | +.1595 [+.0006,+.2912] | +.0323 [−.1058,+.1588] |

The typed remainder keeps all deletion estimates beyond
+.02, but its full interval crosses zero. Neither remainder
is equivalent within ±.02. Three matched starts have no
other-fold examples at their full paired width, and both
laws revert to equal odds there. The decision is
**UNASSESSABLE / OPEN**. E1931's earlier conditional onset
result uses a different matched opportunity rule and still
stands. This test concerns observed spelling distributions
conditional on supplied lengths and same-line candidates.

## Verification

The two analytic outputs agree byte for byte at
`c52d3705e14d347dfd60bca7c76d0649e42e557e66183a36bd3ae0b4fabfb871`.
Output-only inspection reconstructs opportunities, exact
paired odds, coverage, group means and decisions. Producer
1.34 seconds and auditor 1.38 seconds, both below 102 MiB.
All three inputs each consumed one producer and one auditor
pass at `ba02c400978371bb94ddce76f9c185af20269635`. Both
phases close. No older result body, original transcription,
protected material, images or outside source entered the test.

Next test a documented intervention in known writing.
E013's paired spellings allow measuring whether expansion
changes the remainder score at exactly matched archived
line roles and widths. Such a control can calibrate what
these region scores respond to. It supplies no word
reading or independently confirmed breakthrough for Voynich.

[Protocol](../experiments/E2023_LINKED_ONSET_REMAINDER_PROTOCOL.md) |
Closure
