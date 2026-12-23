# Preserving repeated positions rules out 30 under the scoped inverse-v101 chart

**16 December 2026.** Even with a different one-to-one alphabet per panel, free omissions, free slot order and independent whole-caption reversal, the 92 agreed single words need at least **31** entries under the fixed inverse chart. The more permissive mixed-unit test remains open. These are consequences of the previously released pooled E2315 inventories. No individual caption was located or assigned to a panel. No direct Claston reading entered.

A repeated sign at both ends of a three-sign word remains at both ends when reversed. A repeat at the first two positions can move to the last two, but cannot move to the two ends. The old repetition-count test treated both as the same. The new test considers all permitted parses before imposing a constraint.

| Unit rule | Orientation | Disjoint demand | Checked cover | Pooled relaxation including nominal 30 | Common-list interval |
|---|---|---:|---:|---:|---:|
| Inverse v101 | Either | 29 | 31 | **31** | 31–88 |
| Inverse v101 | As written | 31 | 32 | 31–32 | 31–88 |
| Mixed, origins distinguished | Either | 14 | 16 | 30 | 30–88 |
| Mixed, origins distinguished | As written | 14 | 16 | 30 | 30–88 |

**Why 29 became 31.** The [first calculation](ZODIAC_ORDERED_STOCK_FREEZE.md) proved 29 with a single collection of disjoint pattern sets. [Independent verification](ZODIAC_ORDERED_STOCK_CHECK.md) tested whether *one* allocation of 30 could satisfy the same competing demands. It represented each complete parse by equality between every pair of positions. At any unfinished demand at least one remaining slot must be assigned inside it. The check branches over every possible pattern in that set, filling a forced singleton deficit directly. It prunes a branch when **disjoint** remaining demands alone exceed capacity. The 30-slot search failed in 14 distinct partial allocations with reversal and four without, both in the first round. This uses overlapping constraints jointly, never by adding their totals. The independent check shares the scoped chart and the old numeric panel-coverage helper. Its threshold search and equality representation are separate. Aggregate decision

The two upper columns answer different questions. The inverse and mixed covers passed independent integer-flow checks for the subset inequalities. They can be padded with unused slots. They omit consistent panel assignments and alphabet maps. The 88 upper bound is inherited from E2315's fixed-spelling construction, choosing one permitted parse per spelling. No wildcard stock copy was needed. The generous mixed case even permits switching tables inside a word. Its repeated-position calculation retains source identities, whereas the old mixed profile relaxation permitted all partitions of each reachable length. Its simple disjoint lower certificate need not attain the strongest prior bound.

[E2408](E2408_ZODIAC_LENGTH_CONVENTIONS_DECISION.md) allowed an inverse length assignment in 28 slots and a [shared length policy](V101_GLOBAL_POLICY_DECISION.md) in 30. Neither checks repeated positions. All eight panels come from just two exposed physical groups. These calculations leave E2410 closed, do not assign labels to figures, and imply no name, language or preferred reading convention.

The initial code freeze was `a4685db2cb`, independent check `e388637f36`. Time was 0.44 and 0.98 CPU seconds in the two first passes and 0.48 in the independent check, with peak working sets below 27 MiB. An invented pre-freeze resource check exposed a Windows pseudo-handle width issue, corrected and retested before calculation. No input or computation cap failed.
