# What do a few correctly paired Copiale lines leave interchangeable?

**Even with the correct passage addresses, two lines left observed cipher signs with different documented letter values interchangeable on all 60 pages tested.** Eight lines reduced that collision to 19 of 30 even pages and 22 of 30 odd pages. In a retrospective best case, the smallest subset that distinguishes every pair of signs distinguishable from the full half contains **exactly 30 lines in each half**. Isolating a count vector does not identify its plaintext value.

## Inputs and proof

The E2333 adapter authenticated the exact 1,017 MODELTRAIN row prefix (722,857 compressed ledger bytes). We projected cipher counts only, preserved all 126 observed sign types, and saved the memberships, selected row addresses and digest before inspecting the prior documentary key. The 79 supplied codes add no missing inventory member. They comprise 44 determinate letters, 26 spaces, five ambiguous assignments, three multiletter values and one contextual code. Forty-seven inventory signs lack a supplied entry. Within each physical page, an address hash chose nested panels of two, four and eight lines. All 60 pages had eight. Different pages contribute disjoint panels; the two halves reuse the code inventory and documentary key. [Frozen selection](COPIALE_SHORT_FRAGMENT_RULES.md) · [E2333 adapter and earlier full-line calibration](E2333_COPIALE_COUNT_KEY_REPORT.md) · [E2342 page totals](E2342_PAGE_COUNT_FINGERPRINTS_REPORT.md)

For each sign, form its count in each selected line, in order. Exchanging the single-letter assignments of signs with identical vectors subtracts and restores the same count for each affected letter on every line. In the two-line panel on page 2, signs `ah` and `c.` had the identical vector (1,0). The documented letters are e and l, respectively. Both assignments contribute one e and one l on the first line and neither on the second. The program re-added the two assignments and verified equality.

For a simple swap of two *different* single-letter values with all other assignments fixed, different count vectors necessarily change a predicted total. More general identifications do not follow. Two signs with the same value can exchange it regardless of their counts. And three distinct columns (1,0), (0,1), (1,1) permit the first two to denote L and the third R, or vice versa, yielding the same contributions to both letters on both lines. The two interpretations disagree at every sign. [Executable controls](../tests/test_copiale_fragment_bound.py)

## Counts by historical half

Each short-panel row sums over 30 pages. The first three columns partition 3,780 sign-by-panel opportunities (126 per page). “Different-letter signs” counts the **observed** members of the 44 documented single-letter codes that admit a swap with another documented, different letter. The all-line references each count the 126 types just once.

| Fitting half | Lines per panel | Unseen | Observed with identical competitor | Observed unique vector | Different-letter signs | Pages with observed different-letter swap |
|---|---:|---:|---:|---:|---:|---:|
| Even | 2 | 2,383 | 1,298 | 99 | 816 / 1,320 | 30 / 30 |
| Even | 4 | 1,952 | 1,164 | 664 | 511 / 1,320 | 30 / 30 |
| Even | 8 | 1,665 | 404 | 1,711 | 48 / 1,320 | 19 / 30 |
| Even | All 508 | 15 | 0 | 111 | 0 / 44 | 0 / 1 half |
| Odd | 2 | 2,357 | 1,315 | 108 | 828 / 1,320 | 30 / 30 |
| Odd | 4 | 1,939 | 1,193 | 648 | 558 / 1,320 | 30 / 30 |
| Odd | 8 | 1,628 | 459 | 1,693 | 81 / 1,320 | 22 / 30 |
| Odd | All 509 | 10 | 4 | 112 | 0 / 44 | 0 / 1 half |

The numbers of **unordered** observed different-letter pairs at two, four and eight lines were 1,826 / 444 / 24 (even) and 2,015 / 537 / 47 (odd). Among unseen codes there were a further 2,430 / 457 / 89 and 2,229 / 509 / 75 different-letter pairs, respectively. For eight-line panels the affected documented codes, including unseen ones, accounted for 17,129 occurrences out of 30 × 14,768 in the opposite odd half and 25,333 out of 30 × 15,988 in the opposite even half. These are repeated exposures to the same opposite text. The machine records retain every page, membership, and the exact collision counts. Source partitions · Delayed documentary comparison

## How few deliberately chosen lines suffice?

Two full-half columns that differ require at least one line on which their counts differ. Taking one such constraint per distinct pair, disjoint sets of possible separating lines initially proved lower bounds of 27 even and 28 odd; simple covers gave 31 and 33. Removing redundant supersets reduced the problem to 91 and 85 constraints. An exact search branches on every possible way to satisfy one unsatisfied constraint. It prunes by the disjoint-set lower bound and skips a branch when an already exhausted branch at the same budget leaves a subset of its constraints. Direct comparison of every column verifies both upper witnesses. On each half, budgets through 29 were exhausted, and a specific set of 30 lines sufficed. The full even half has 112 distinct columns, the odd half 115. All signs with an identical full-half column stay together.

The first bounded search without dominance pruning timed out at 29 lines on the even half; its best interval was 29–31. The independent upper and lower checks with pruning settled it within the same per-half cap. The certificate file lists the 30 actual zero-based source rows for each upper witness and branch counts for the exhaustive lower proof. A second implementation rebuilt the constraints from the source prefix, checked the actual 30-row choices, and independently returned impossible at 29 and possible at 30 after 6,772 and 2,443 memoized states. The solver also agrees with enumerating all subsets on small fixtures. Replay. Exact bounds and witness lines · [Search and verifier](../tools/copiale_fragment_minimum.py)

This is a necessary information limit for additive count readers, measured on previously exposed historical material. It leaves word order, context-dependent codes, missing key entries, and which values a reader can actually recover as separate questions.
