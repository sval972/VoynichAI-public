# E2054 — Follower endings and documented expansion identity

## Plain-language summary

Do similar-looking words that expand to the same spelling tend to
have more similar surrounding words? In the historical edition we
used one marked shorter occurrence at a time. We compared longer
lookalikes on other lines that had the same documented expansion
with longer lookalikes that expanded differently. We held the donor's
run position and next-word width comparable. Following words had the
same final character 13.28% of the time for matching expansions and
8.90% for different expansions, after page weighting. The uncertainty
range allows no advantage, so this cue remains uncalibrated. A useful
next route is to test a different prediction about how many separated
changes a proposed manuscript spelling process would need.

## Frozen result

The exact alignment and original conservative runs reconcile
59,158 accepted and 4,068 excluded records, 11,347 runs, 123 page
events and the 9,231 genuine marked queries. No gap between two
conservative runs is treated as a word adjacency.

| Query disposition | Count |
|---|---:|
| Missing original successor | 1,701 |
| No eligible distinct-line longer donor with successor | 4,242 |
| Only one recorded donor expansion class | 2,724 |
| Both classes, no shared role and follower width | 320 |
| Matched query | 244 |

The matched queries cover 50 page events with 62 informative queries
in 29 pages, meeting both gates. The matched common weight is 287.
Counts before weighting are 326 same-expansion and 441 different-
expansion donor instances. The primary effect is equal-page follower
ending agreement among the two documented expansion classes, with
shorter occurrence weight held equal within page.

- Agreement is 13.279% for matching and 8.903% for differing expansions.
- Difference is +4.376 percentage points, central 95% page range
  [−3.061, +12.263].
- Every single-page deletion remains positive, ranging from
  +2.424 to +6.506 percentage points.

The prescribed result is **OPEN**. The point and deletions clear the
+2 point margin. The interval crosses zero, and it is also wider
than the equivalence band. The result cannot validate a classifier
for expansion identity. The complete diagnostic pool includes 1,410
exact written matches between donors with successors and the query's
documented expansion. Literal matches and matching recorded
expansions are separate tallies.

## Audit and limits

Both implementations produced a byte-identical result
`a0bdde5aaedfc03cf42c81a6dd68db182737296d299aad26cee5fbe0ac1b30f3` under freeze `be8a1d0d19e1eb7e7c2c87292079b5cad43f3b9e`.
Both new phases used the same two checked historical files exactly
once each. Both completed and close, taking 3.54 and 3.11 seconds
and under 327 MiB. Independent verification repeats source and record
counts, the exact geometry, frozen gate, rates and packing bounds
from the new outputs. No raw edition, protected material, image,
outside source or native Voynich text entered.

This remains a previously assessed edition with literal expansion
labels and a small, selected matched cohort. The positive estimate
does not calibrate the use of follower agreement on native Voynich
words. No language, reading or intermediate breakthrough follows.

[Protocol](../experiments/E2054_DOCUMENTED_FOLLOWER_CONTEXT_PROTOCOL.md) |
Closure
