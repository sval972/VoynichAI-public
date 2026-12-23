# I–J | Which adjacent letters survive every minimum edit?

22 December 2026 · Capacity only. [E2307](../E2307_TRANSCRIPTION_CUT_ALIGNMENT_REPORT.md) mapped FSG to EVA under fitted substitutions and checked placements of recorded boundaries across all optimal paths. [U](../length_stock/UV.md) excluded unequal strings and [E2445](../cut_inventory/limitations.md) showed how a one-index mistake could manufacture adjacency. The registry and E overlap review identified no count of invariant exact letter adjacencies on complete ordinary IT/ZL rows separated by a single deletion. No actual space decisions required.

## Convention

A path edits a first prefix of length i to a second of length j. A vertex (i,j) is only a pair of prefix counts. Even if all paths visit it, a deletion can visit two j positions for the same i, or two i positions for one j. Selecting either side of an insertion is a convention. For an internal position to be localized here, the step entering the vertex and the step leaving it must **both** pair equal letters at those same indices in every optimal path. Requiring both excludes a substitution or extra letter next to the position. The two letters may still be editorial readings of different physical marks.

For length n+1 against n let p be the zero-based omitted letter index in the longer row. The first p letters must match the shorter prefix and all n−p remaining letters must match the suffix. Hence possible p form an interval [a,b] from n minus longest matching suffix through longest matching prefix, empty when reversed. Each p gives one unit-cost path. At a shorter internal index j, the longer index is j before p, j+1 after p and neither when j=p. Invariance requires j<a or j>b. The count is max(0,a−1)+max(0,n−b−1). On one path there are max(0,n−1) minus one for an interior p. Report the full range of extra opportunities that would depend on choosing a path.

[Independent computation](../../tools/letter_paths.py) builds a shortest-path graph with insertion and deletion cost one. Count prefixes and suffixes by dynamic programming. Each optimal vertex occurs in their product of paths. For a consecutive pair of zero-cost diagonals use the product before and after both edges, provided both are optimal edges. Compare to total paths for invariance. The tiny reference materializes paths and deduplicates correspondence sets independently.

|Invented pair|Substitution cost|Paths|Distinct exact link sets|Universal exact letters|Universal internal vertices|Universal adjacent pairs|
|---|---:|---:|---:|---:|---:|---:|
|baac / bac|1 or 2|2|2|2|2|0|
|abcd / acd|1 or 2|1|1|3|3|1|
|abc / ab|1 or 2|1|1|2|1|1|
|ababa / aba|1 or 2|4|4|0|0|0|
|abcd / axyd|1|1|1|2|3|0|
|abcd / axyd|2|13|1|2|2|0|
|ab / ba|1|3|3|0|0|0|
|ab / ba|2|2|2|0|0|0|

For 129 identical letters against 128, 129 paths leave zero invariant adjacent pairs although any one path offers 126–127. Adjacent substitutions can instead produce many paths with identical exact links. Two unit costs versus a substitution of cost two matter outside the one-deletion regime. Exact single deletion paths already cost one and adding any other edit costs more.

The initial compact count returned −1 for a shorter empty invented string. Corrected to zero before use. All 1,922 binary string-pair/cost checks through length four, swapping, reversal, direct deletion enumeration and long repeat test passed. Run `python -I -B -S tools/letter_paths.py`.

## K · Prospective projection

Verify the entire E masked receipt from fresh guarded sources. Among 109 unequal widths only, erase separators before character comparison. Require difference of exactly one letter in length and a nonempty interval. Count by quality, which reading is longer, split, sheet and gathering with corresponding omissions. Retain totals of letters, paths, shorter internal positions, invariant pairs, path-dependent losses and unique versus ambiguous cases. Independent calculation deletes each candidate index and counts consecutive matching letters shared by every candidate. No real cut positions, paths, case keys or characters exported. Stop on discrepancy. No comparison of spacing or prior answer access.
