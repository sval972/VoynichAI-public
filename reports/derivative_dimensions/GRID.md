_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# A–D · Can one integer convention reproduce the archived heights?

**No exact fit in the frozen grid.** Every request separately admits an exact result even among factor-four rules. Two individually explainable requests can have disjoint sets of compatible rules. Reporting only that every height is individually possible would hide that conflict.

## Inputs and accounting


* Inventory gives the complete height histogram, range 547–619. There are 39 pairs plus one single verso. The signed differences from floor(360h/w) at −2, −1, 0, +1, +2 are 1, 14, 42, 21, 1.
* Of the 79, 42 are strictly the lower integer and 21 strictly the upper integer. None is an exact continuous hit. **16** lie outside {floor, ceiling}. For nonintegral ideal height, those two integers exhaust the inclusive one-row interval. At the single integral quotient only one integer is floor or ceiling, and the archived height is one lower. Thus **15** violate |Hw−360h| ≤ w, with 64 inside. The two flags occur on respectively 3 rectos and 13 versos, and 3 rectos and 12 versos.
* There are 56 distinct requests even counting just extents. Forty-nine occur once, three twice, and one each four, five, six and nine times. No repeated geometry gives different heights. No extent pair or full rectangle occurs in **both** orientations. A mapping from geometry alone could reproduce this imbalance on the observed support. That does not identify the mechanism or isolate an orientation effect.
* The original method in blue_scope.manifest sets x and y by flooring one eighth and one twentieth of the original dimensions, then removing equal margins. Every request satisfies x=floor((w+2x)/8), y=floor((h+2y)/20). This checks internal consistency only. For example w=720 admits both x=119 and 120 for different implied originals. No independent source dimension was read.

## One policy for the whole ledger

All arithmetic and non-enlarging results use the [specified conventions](PLAN.md). F, C, N mean floor, ceiling, half-up. `vector` indexes equal predicted height lists across all requests. `exact_no_up` excludes hits needing enlargement. `over_one` compares the saved height with each *integer prediction*, distinct from the original continuous tolerance. Every intermediate size is positive. All factor 8, 16 and 32 outputs require enlargement, none of the other outputs does. The automatic scale is four on all 79.

|Scale|No possible rule, files / distinct|Most exact under one rule, files / distinct|
|---|---:|---:|
|1|16 / 15|42 / 28|
|2|10 / 9|49 / 29|
|4 or automatic|0 / 0|55 / 39|
|8|0 / 0|45 / 26|
|16|9 / 1|25 / 16|
|32|33 / 21|16 / 12|

Family checks separate requests with no possible rule from those still in conflict after removing such requests. A zero in `common_on_possible` with an empty possible set is a reporting convention only. Every nonempty family of individually possible hits here contains two incompatible hit sets. Across the entire grid the best exact count comes from factor four or automatic, outward rounding and final half-up. Saved minus predicted gives −1, 0, +1 on 12, 55, 12 files and 10, 39, 7 distinct geometries. All three final roundings on those outward spans stay within one integer row. This is descriptive agreement, with no change to the original rule.

There are 168 specifications. All eight axis conventions coincide for divisor one. At divisor two, ceiling equals half-up for integer numerators, so extent C/N and edge C/N each coincide. Invented integer rectangles witness every other distinction (141 distinct functions). On the archive just 117 vectors remain as all 24 automatic specifications coincide with their fixed-four counterparts. **No exact survivor** even after each deletion. Dropping each of 39 complete pairs, the singleton, either whole orientation, or all copies of each of 56 geometries leaves every one of the 117 classes distinct. The unpaired omission count is separate from pair omissions. No category of exposure or original admission was altered.

## Verification

Integer implementation and rational verifier agreed on all 13,272 size and enlargement predictions. Deletions checked by both projecting vectors and testing containment of every disagreement set. Fixtures include half ties, boundaries, whole-block translations, scale changes, incompatible duplicate heights, enlargement, nonpositive spans, irregular pairs, hash, field, ownership and URL failures. During fixture development an expected refusal at offset 119 proved wrong by the offset equation above. We now accept both consistent origins and reject 118. An initial count of algebraic aliases omitted divisor-two ties. Invented checks exposed that identity and an accidental collision on a short fixture grid, resolved on a wider invented domain before matching. No rule was added.

Replay offline with `python -I -B -S tools/check_archived_dimensions.py test` for inventions or `python -I -B -S tools/check_archived_dimensions.py check` to verify saved aggregates. All observed sizes constrain compatibility only. They cannot authenticate a server process or certify preserved margins.
