# E2036 — Most historical replacement pairs have distinct expansions

## In plain language

A pair of abbreviated spellings can look related if one unit in
one spelling is replaced by two in the other. We checked such
pairs on separate lines of a historical edition that records
how each word expands. In 131 of 558 pairs, the two expansions
were spelled identically. In 427, they differed. The replacement
pairs shared expansions more often than comparable single-insertion
pairs. The resemblance still gives a weak clue to shared identity
in this edition. Next use Voynich TRAIN lines to test whether
the exact replacement fragments recur across unfamiliar contexts.

## Known written and expanded forms

The E1792 roster is reproduced with 20,050 paired positions,
123 page events and 1,606,493 cross-line word pairs. Before
and after expansion, the two forms have 3,833 and 3,402 ordinary
one-edit pairs. The table retains pairs touching at least one
documented change and gives the exact expansion-match count.

| Abbreviated relation | All occurrences | Touching a documented change | Same expanded spelling | Pages with change-touching pairs |
|---|---:|---:|---:|---:|
| Single substitution | 2,968 | 1,179 | 52 | 113 |
| Single insertion or deletion | 865 | 198 | 5 | 70 |
| Replacement only | 1,256 | 558 | 131 | 111 |

Replacement-only equal-expanded share is **23.18%**
[16.93%, 29.72%] with equal page weighting. All one-page
deletions stay between 22.48% and 23.39%. There are 427 distinct
expanded spellings among 558 probed pairs. This meets
**DISTINCT_MAJORITY**.

At matched page and short/long written widths, the replacement
share exceeds the insertion share by **23.05 percentage
points** [12.04, 34.18]. The 83 matched opportunities cover
56 width cells across 49 page events. All deletions exceed
21 percentage points. Both gates pass. The comparison
controls the widths of both abbreviated forms and preserves
actual expanded identity as the outcome.

A positive relation can be more informative than another and
still identify the same written expansion in a minority of
cases. These are two recordings from one aligned edition.
Written equality may combine distinct meanings, and distinct
expansions may have linguistic relationships. This bounds an
interpretation of surface resemblance in a known source.
No native Voynich comparison or translation is part of this study.

## Verification and disposition

Both analyses agree at `8c547e18a7dede9356552f69d802225fc50e6060d537f05369921053d6fe4bed`.
Freeze `3b56e359749714e650ea16948978f0906a33fc7c`.
Output-only verification reconstructs every page and width cell,
both source counts, the exact support and same-expansion numerators,
and all group ranges and deletions. Producer and auditor times
are 4.88 and 13.17 s, with peaks below 260 MiB. Both exact E013
historical passes are consumed and closed. No Voynich, raw,
protected or outside material entered.

[Protocol](../experiments/E2036_HISTORICAL_REPLACEMENT_IDENTITY_PROTOCOL.md) |
Closure
