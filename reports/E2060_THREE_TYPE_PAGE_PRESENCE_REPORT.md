# E2060 — Three-type page presence leaves isolated pairing unresolved

## Plain-language summary

A page can contain longer and shorter words that look related.
We asked whether three linked types appear together beyond what
isolated pairs can explain. We gave the model each type's chance
of appearing on the page, using the exact group stock and the page's
roles, widths, opening signs and ending signs. We also kept
separate evidence from each transcription and count of signs.
Both IT replacement comparisons had enough examples. The estimates
give no clear direction. ZL and the insertion comparisons had
too little support. Next test whether a physical companion page
helps predict which opening and ending units occur together
within a word after their separate counts are held fixed.

## Frozen result

The original 682/1,575 strict lines and 5,682/14,251 words and
E2058's type-pair counts reconcile exactly. A replacement chain
uses three different types in ascending widths with an exclusive
one-for-two replacement at both links. An insertion chain requires
pure insertion at both links. The expected centered score is zero
under any mixture of independent singleton and pair blocks at the
given three one-type presence probabilities. Arbitrary couplings
within a pair leave this necessary prediction unchanged.

The analysis holds the exact endpoint-conditioned reference from
E2059. Width-only differences use the same mobile cases as a
diagnostic. Some paths are excluded because all three types must
each occupy exactly one of the same two pages. Their odd-order
product cancels over the two pages under every feasible assignment.

| Panel | Relation | Mobile opportunities / groups | All three present / groups | Exactly cancelling page cases | Endpoint effect [95% range] |
|---|---|---:|---:|---:|---:|
| ZL typed | Replacement | 98 / 12 | 16 / 8 | 20 | Unassessable |
| ZL canonical | Replacement | 201 / 11 | 24 / 7 | 62 | Unassessable |
| IT typed | Replacement | 1,207 / 15 | 255 / 14 | 156 | −3.17 [−20.94, +7.40] |
| IT canonical | Replacement | 3,670 / 16 | 683 / 13 | 358 | +14.18 [−4.27, +44.79] |
| ZL typed | Insertion | 73 / 13 | 16 / 7 | 14 | Unassessable |
| ZL canonical | Insertion | 65 / 11 | 13 / 5 | 16 | Unassessable |
| IT typed | Insertion | 538 / 14 | 146 / 12 | 46 | Unassessable |
| IT canonical | Insertion | 564 / 15 | 149 / 11 | 42 | Unassessable |

Rates are centered products per thousand retained type-triple page
opportunities with equal group weighting. Require 1,000 opportunities
in 15 groups and 100 full presences in 12 groups. Both supported
results are **OPEN**. The corresponding width-only diagnostic
effects are −15.46 [−66.23, +14.50] and +4.76 [−38.61, +52.95].
The joint result is **UNASSESSABLE**. The conditional test leaves
isolated pairs possible. It is consistent with other mechanisms too.

## Verification and disposition

New output digest `b350cab5a080da5239850673c4ee577210393d3b40bc91255f841438238eb8b9` agrees
exactly in both phases under freeze `b0c7ac8d93587523d9970c369322921c30710022`.
Producer 6.24 s and audit 7.48 s, peaks below 103 MiB. Output-only
verification reconstructs exact page and type probabilities, centered
products, the factored audit, complementary exclusions and gates.
The earlier invented version before the complementary guard is
preserved. The final invented path and a separate pair-marginal
preserving signed control passed before actual access, along with
48 regression checks.

Both new strict E008 TRAIN passes consumed and closed. No raw,
protected, external data or images entered. Conditional vocabulary
stocks and codepoint units remain supplied. The test establishes
neither a reading nor an independently verified breakthrough.

[Protocol](../experiments/E2060_THREE_TYPE_PAGE_PRESENCE_PROTOCOL.md) |
Closure
