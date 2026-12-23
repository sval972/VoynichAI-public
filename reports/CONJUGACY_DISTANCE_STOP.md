_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Exact distance leaves too few herbal sheets


## What was counted

Use the [physical collation audit](CONJUGATE_SHEET_SPLIT_FEASIBILITY.md) of Layfield and Davis Table 5, independent of their vocabulary-optimized permutation. It records 27 complete development sheets across the manuscript, 21 represented by one leaf, ten by neither. [Page geometry](PHASE1_FINITE_VOCABULARY_AND_HERBAL_SUPPORT.md) limits this check to ordinary H sides through the early herbal gatherings. Its 80 sides include only one from the next block beyond Q1–7. The released collation has no complete development pair in Q8. In Q1–7 the numbered pairs were checked for nested eight-position geometry. Grant every such quire even if its regularity, repairs or completeness would be disputed. No reconstruction from similarity, renumbering by eligibility or expansion to later foldouts.

| Q1 through Q7, respectively | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Leaves with an H side |6|5|8|8|4|4|5|
| Complete sheets |3|1|4|4|1|1|2|
| Sheets with ≥3 alternatives at numbered distance |0|0|2|2|0|0|0|
| Upper limit allowing unknown spacing |1|0|2|2|0|0|1|

A foil is one unordered non-conjugate pair in the same quire, allowed to share an endpoint. An offer combines it with a true sheet at identical absolute distance. Reusing a foil or comparing multiple faces does not give new sheets. All split combinations remain allowed. “Both” requires H on both faces of each leaf and, where applied, one common hand and Currier class through all selected faces. “Either” grants any matching face. The width sensitivity requires 60 **raw valid P0 segments** on each selected face in each reading. This is only necessary for a P0-only field. Other field definitions retain the more generous no-width ceiling.

| Screen | Faces | Leaves | Sheets / quires | Anchored offers / sheets | All offers | ≥3 sheets / quires | Any spacing upper, sheets |
|---|---:|---:|---:|---:|---:|---:|---:|
| Either |79|40|16 / 7|7 / 5|31|4 / 2|6|
| Both |78|39|15 / 7|7 / 5|30|4 / 2|6|
| Either, same hand and variety |79|40|16 / 7|6 / 4|21|2 / 1|5|
| Both, same |78|39|15 / 7|6 / 4|20|2 / 1|5|
| Either, same and width |68|37|13 / 6|6 / 4|17|2 / 1|4|
| Both, same and width |62|31|8 / 5|1 / 1|5|0 / 0|1|

Rows are separate screens. Exact counts use the released H inventory, concordant recorded hand/variety metadata and original folio numbers only. Actual clean 60-word eligibility, comparable word lengths and exact extant-leaf steps across gaps are unknown. No foil independence is assumed. Even the generous 31 offers arise from five sheets with zero, three with one, four with two, two with four and two with six. Only the last four qualify, hence at most four independent eligible contrasts and possibly fewer.

## Geometry and identification

For increasing leaf coordinates, at distance d from an anchor only the positions ±d exist. Its mate occupies one. Even pooling the two endpoints gives at most two other pairs. Keeping direction gives none. For an arbitrary alternative at distance d, either its left endpoint is strictly to the left of the true interval or its right endpoint is strictly to the right. Charge it to that exterior endpoint. Each exterior point supplies at most one such partner inward. Thus three exterior leaves are necessary. For m available leaves, the j-th nested sheet counting from the inside contains at least 2j available endpoints. At most max(0, floor((m−3)/2)) sheets can qualify, capped by the number of sheets. The table also checks actual exterior availability. These bounds work with unequal positive gaps and global reversal. They do not assume knowledge of the extant order where the binding differs from numbered order. A reordered non-nested layout needs separate evidence.

With the same leaves used once each and distances preserved only as a multiset per quire, the longest nested edge joins the two extremes. Only that pair realizes the diameter. Remove it and iterate. This fixes the whole matching even for a subset of complete pairs, unequal gaps or reversed order. The empty subset is trivial. For crossed pairs, (0,1),(2,4),(3,5) and (0,2),(1,3),(4,5) both give distances 1,2,2. Allowing endpoint reuse and omissions also breaks uniqueness. Replace (1,2) in (0,3),(1,2) by (0,1). If all original endpoints must occur and pair count is unchanged, reuse is impossible.

An invented continuous iid score for a shared sheet compared against two other scores wins each fair comparison with probability 1/2, but both with probability 1/3, not 1/4. With twelve contrasts sharing that score, all wins have probability 1/13. Fair marginal signs themselves need justification. Matching controls by distance alone cannot supply exchangeability or independent replication. No language, content or production conclusion follows.

[Checks](../tools/conjugacy_capacity.py) • `python -I -B tools/conjugacy_capacity.py` verifies both public metadata digests, recomputes offers by pair filtering and independent forward stepping, and tests all 8,550 perfect matchings for 510 point sets up to eight leaves. It checks all 15 nonempty subsets of four nested sheets for each of 2,187 gap profiles. No lexical inputs.

## Earlier work

[Split audit](LEXICAL_SPLIT_SCOPE_2026-11-30.md) found mates in TRAIN for ten of sixteen eligible old E1492 VAL targets. E2271 crossed sides of one leaf. [E2368](E2368_FACING_EDGE_CONTINUITY_DECISION.md) compared proposed page turns on eleven sheets and stopped at historical calibration. [E2386](E2386_CONJUGATE_COVERAGE_DECISION.md) used twelve directed offers on nine sheets across six quires with VAL queries, split-matched TRAIN alternatives and one folio of distance tolerance. It asked about marginal vocabulary coverage over other training material. One ZL foil had no usable words and the full ZL contrast was unavailable. Its estimates do not answer this exact-distance question. No substitution for the failed prerequisites.
