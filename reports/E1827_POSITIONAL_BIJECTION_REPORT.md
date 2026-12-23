# E1827 — The reversible code comparison lacks common support

## In plain language

A reversible renaming of signs keeps the number of positions
where two words differ, even if each position uses its own
renaming. We used this fact to test whether line endings and
line interiors can share the same underlying spelling-pair
law. We compared identical word widths on the same two lines
in each case.

The full IT reading had enough cases. Line-final words there
differed at more positions, in both ways of counting signs.
The ZL and agreed-reading comparisons had too few matched
line pairs. The result leaves the joint question unassessed.
Next test a different prediction of a single role-specific
sign alphabet. Such a code preserves nonadjacent repeats of
a sign within one word, so that question can be tested on
matched final and interior words from the same line.

## Frozen evidence

**UNASSESSABLE_POSITIONAL_BIJECTION**. The agreed cohort
has 55 matched line pairs in 12 groups. Full strict ZL has
78 pairs in 13 groups. Both miss the 250-pair and 20-group
gates, so they have no directional estimate. Full strict
IT has 456 pairs in 26 groups and passes. Its role effects
are per matched line pair and weight physical groups equally.

| IT unit map | Final − interior mismatch fraction | Group range | All group deletions |
| --- | ---: | ---: | ---: |
| EVA | +.178033 | [+.103432,+.253879] | [+.158488,+.193155] |
| STA1 | +.154767 | [+.073839,+.238667] | [+.134291,+.170958] |

The IT diagnostic includes 444 nonidentical final pairs
and 908 nonidentical interior pairs. The other-position
components contribute +.134256 and +.103921, so the
diagnostic gap extends beyond the last position. Its
direction is conditional on the IT cohort. It does not
establish a general manuscript result, rule out a role
change in the underlying word law, or identify meaning.

## Audit and closure

**AUDIT_PASS**, maximum delta 1.39e−17. Producer 5.90
seconds and auditor 6.04 seconds, under 100 MB. Two exact
E008 TRAIN passes closed, with no raw, protected, image
or outside access. Freeze `5b9bbee2e388c9095e326a23efa794837e5f803e`.
[Protocol](../experiments/E1827_POSITIONAL_BIJECTION_PROTOCOL.md)
and closure.
