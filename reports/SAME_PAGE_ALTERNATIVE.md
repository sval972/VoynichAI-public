_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# The cross-line excess could be entirely on the same page

19 December 2026. **The published counts permit opposite conclusions.** Two arrangements of the same invented spellings fit the verified line capacities. In one, no spelling occurs on two different sides of the same sheet. The other has more frequent matches between sides of a sheet than between sheets. Both have zero matches within a line. Neither arrangement estimates the actual distribution.

## The thresholds

Use the [full inventory](SHEET_PAIR_ACCOUNTING.md) including singletons. Take all unordered pairs of distinct token positions, weighting each pair equally. The reference is 6,587 equal pairs out of 1,610,421 between sheets, about 4.090 per thousand. Within sheets start with 2,560 out of 436,855. A page here means one written side. A leaf includes its enrolled sides. Compare each scale separately.

| Exclude pairs inside one… | Remaining same-sheet opportunities D | Fewest excluded matches to lose the excess | Concentrated invention, remaining matches | Spread invention, remaining matches |
|---|---:|---:|---:|---:|
| Side | 318,530 | 1,258 | 0 | 2,220 (6.970 per thousand) |
| Leaf | 213,318 | 1,688 | 0 | 1,521 (7.130 per thousand) |

Subtract the sum of choose(size, 2) across units from the original denominator. With x equal pairs inside units, the remaining rate is (2,560 − x)/D. The first integer x giving at most the reference rate is 2,560 − floor(6,587 D / 1,610,421). Both thresholds and the preceding integers were checked by cross multiplication. Neither threshold gives equality here. The leaf calculation already excludes every same-side pair. It does not subtract those pairs twice.

## A finite counterexample on the enrolled geometry

The reproducible check uses the [five published sheet and private-type margins](PRIVATE_SHEET_SHUFFLE.md) and only the previously approved E2394 numeric geometry, Git blob `4b0c6608e9e2edd16da116567596da94a3ff381d`. It verifies the fixed local Git and config hashes, object identity, canonical schema, distinct rows, collation and totals. There are 226 lines, 19 sides, ten leaves and five sheets. Only capacities and their nesting enter placement. No native words, support patterns, draws or archived count arrays entered this calculation.

* Construct one inventory before consulting placement. Give the 628 private singleton types one token each and each of 37 other private types two. For the 218 shared types, one invented solution uses 166 doubletons and 52 types with multiplicities 18–21. Their combined 1,322 tokens give 9,110 pairs. Allocate integer multiplicity vectors by remaining sheet capacity, largest first. This places 2,523 of those pairs within sheets. The private doubles supply the remaining 37. This is a mathematical witness only.
* Use exactly two deterministic placements. Assign repeated types before rarer ones. In one, stay on the same side where possible and favor distinct lines. In the other, favor leaves, then sides, then lines with fewer copies of the current type. Keep every side attached to its original leaf. No optimization loop or selection among seeds.
* Replay each line against its capacity and rebuild every sheet bag from the filled slots. Independently visit all 2,047,276 unordered pairs, classifying by the first level at which the two positions differ. This verifies the denominators separately from subtraction, both equal-pair totals, the five original margins, 883 types and the private/shared split. The spread example puts 340 matches on the same side and 1,039 on the same leaf. The concentrated example puts all 2,560 inside both. Each meets the [306 same-line upper bound](CROSS_LINE_SHEET_BOUND.md) even if the true allowance were zero.

The fictitious geometry smoke check (`python -I -S -B tools/side_cluster_inventions.py test`) passed before the authorized in-memory check (`geometry`). No assignments or individual capacities were exported. These constructions match the specified margins. They need not match unpublished bags, the historical draws or any other property of real spellings.

