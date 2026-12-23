_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# Can two exposures be located for each contrast?

Stage I, 22 December 2026 · Opportunity and address audit only · [Power plan](plan.md)


## Which evidence entered?

The [E2427 pre-outcome rule](../../experiments/REPEAT_CUT_ADMISSION.md) requires a literal eight-letter window with four letters either side of the center. Compare occurrences on different sheets with opposite recorded IT cuts. Every IT row is strict. Whole concatenations had to agree across editions. That old selection also depended on ZL quality. Therefore it is already a conditioned population.


The 1,355 eligible lines yield 151 strings, 627 incident sites (263 split and 364 joined), 459 lines (284 TRAIN and 175 released VAL), 97 faces, 43 sheets and 16 gatherings. The 530 pairs include 163 TRAIN-only, 285 mixed and 82 VAL-only. No independent replication credit. Of the offers, 395 also match the six adjacent division flags. The sheet ceiling for those alone is 18. Requiring different gatherings alone gives 335 offers and a ceiling of 19. These calculations separate possible denominator confusions and do not redefine eligibility.

## Certificates

Counts · Full constructions and barriers · [Packing](../../tools/ink_packs.py) · [Independent audit](../../tools/ink_audit.py). Cases proceed through site, line, sheet and two-distinct-gathering limits, one omitted gathering in sorted order, then all single and double sheet losses in sorted order. Each successive group of 50 cases has its own cert00 through cert19 file keyed by omission. Each entry gives feasible pair IDs and an upper proof. The first solution allows repeated strings, the second forbids them at sheet and gathering levels.

|No reuse of|Maximum|Also distinct strings|
|---|---:|---:|
|Site|173|—|
|Line|141|—|
|Sheet|20|20|
|Gathering, two per pair|8|8|

A checkable 20-string construction is p005, p015, p053, p108, p141, p168, p219, p259, p396, p399, p400, p431, p445, p449, p450, p452, p455, p470, p526, p529. This certifies capacity only. Each uses two sheets. After removing a barrier of 14 sheet vertices, 17 odd components remain. Each needs a barrier endpoint or an unmatched vertex. Thus at least three of 43 must be unmatched. The same formula (vertices + barrier size − odd components)/2 verifies the unrestricted upper bound in every case. For a distinct-string restriction, try assigning distinct strings on the matched edges. When necessary, branch on one repeated string by excluding it or taking each edge carrying it, subtracting both occupied vertices and that string. The proof tree bounds every branch. The separate checker reconstructs sites by shifted tuples, enumerates comparisons without the producer's cut pools, runs a second blossom implementation, and checks winners and bounds. Tiny subset enumeration covers parallel edges and string conflicts.

|Loss|Both maxima|Number of cases|
|---|---:|---:|
|One sheet|20 / 19|21 / 22|
|Two sheets|20 / 19 / 18|172 / 497 / 226|
|Two sheets, unrestricted 20 but distinct-string 19|different|8|

The eight exceptions each remove q10-1 together with one of q13-1, q13-2, q13-4, q15-1, q17-2, q20-1, q6-2 or q6-4. Removing one gathering gives the same two maxima in every case. The limit is 15 without q20, 16 without q13, 17 without q3, 18 without q2, q7, q8 or q19, 19 without q1, q4, q6, q14 or q15, and 20 without q5, q9, q10 or q17. These are **reoptimized** ceilings. An already assigned pair missing a member cannot be repaired in place.

IT strict-only leaves all counts unchanged. Simultaneous strictness cannot be identified from this roster. Its pre-outcome aggregates say 784 strict and 571 spacing-waived among 1,355. With those totals alone all 459 incident lines can lie in either category, giving sharp allocation bounds 0–20 for the full sheet optimum and 0 to the tabulated maximum for each loss. This is a statement about the hidden quality mask under those totals, not an assertion that every hypothetical allocation agrees with all private evidence. An authorized internal two-strict endpoint filter would be required to narrow it. Do not reconstruct doubtful marks.

## From a page label to an ink location

* The [previous page census](../BLIND_LOCATION_FEASIBILITY.md) and catalogue rule identify simple face references via one label, canvas, service and dimensional consistency. Of 169 approved sides, 35 are composite or panel references and six other labels were unresolved. A catalogue link cannot certify a cached file's bytes, complete page, isolated surface, orientation or safe neighboring material. No image paths were opened or traversed.
* The [whole-row audit](../whole_row/COVERAGE.md) documents breaks, missing numbers and incompatible orders. Its filtered faces do not furnish a row key for this roster. Numeric agreement cannot resolve omitted physical lines. The [prior landmark search](../line_attachment/LANDMARKS.md) found no independent sign-instance roster. Interpolating character centers within word boxes imports segmentation.
* The [Allen lineage](../trace_separation/LINEAGE.md) identifies starting Voynichese rectangles, ZL 3b word IDs and later ink attribution. Corrections, automated placements, confidence filters and shared editorial ancestors can all depend on the apparent separation. The role of IT in the original rectangles is unresolved. A trace-box gap is also not a direct observation of intervening blank ink. Hiding a decision after choosing the crop using that decision cannot establish independent localization. [Earlier strip limitations](../trace_separation/LOCALIZATION.md).

Status by site and endpoint certificates uses only page form and [aggregate label uncertainty](../../tools/ink_exposure.py). 84 plain faces span 421 lines and 577 sites. The other 13 faces span 38 lines and 50 sites. Among pairs, 438 have two plain endpoints (539 distinct sites), 88 one and four neither. At most six plain labels may fail. At least 329 plain lines and 437 sites retain page references by removing the six largest loads. For pairs, maximize incident edges removed by six faces with a branch bound from summing the largest remaining degrees, counting common edges only once in the exact loss. Exhaustive small comparisons agree. This leaves **188–438 two-reference pairs**. These extremes use just the aggregate catalogue constraints. All six failures could be outside these 84 faces. The sheet maximum on plain endpoints is 18 even with distinct strings. At most six disjoint pairs can be lost, so 12–18 is a conservative reference bound. No claim that the lower bound is attained for sheet packing.

Two independently located gap exposures per comparison require two distinct physical rows and verified intended bodies on both sides of each center. The full 530 pairs meet the documentary distinctness requirement. Certified usable pairs from these records alone are **zero**, potentially up to 438 under the simple-label restriction before resolving the unknowns. There is also no certificate of independent repeat photographs at any one site. Required missing evidence includes an independently checked face-to-row map, sign order and ordinal anchors robust to fused or omitted bodies, refusal accounting and label-blind separation from editorial coordinates. Keep every unresolved assignment unknown. No proposed reader or activation.
