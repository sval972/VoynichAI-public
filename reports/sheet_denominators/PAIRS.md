# C · Three different denominators

[Base and admission](BASE.md). Counts refer to unordered pairs of distinct contributing panels. T and V require both ends in TRAIN or both ends in released VAL respectively. X spans the two splits. For different sheets use **only** pairs inside the same gathering, subtracting all same-sheet pairs within each gathering. Each split analysis uses the same restriction. A unit with no such pair contributes no agreement and no rate.

## Counts by exact set of differences

|Domain|Split|Same HLI|I only|H and L only|H, L and I|All|Max no panel reused|One per sheet within, or gathering between|One per gathering|
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
|Same sheet|T|79|2|0|0|81|43|34|13|
||V|33|0|0|0|33|25|23|11|
||X|62|2|0|0|64|30|15|8|
||All|174|4|0|0|178|68|42|13|
|Different sheets|T|170|18|40|0|228|38|10|10|
||V|88|0|0|0|88|20|7|7|
||X|254|12|40|2|308|45|12|12|
||All|512|30|80|2|624|65|13|13|

All other patterns zero. H and L always differ together in these pairs. Equal by a factor = all minus its difference count. Within gatherings 802 = 178 + 624 = 309 T + 121 V + 372 X. Any profile difference occurs in 116, of which 4 are within sheet. Of eight combined mixed gatherings six have only between-sheet profile differences, two have both. For illustration the split is two and two. For H or L all five are between only. In T those between-only/both counts are 3/2 for HLI, 1/2 for I and 2/0 for H or L. In V none vary. For X the counts are 7/1, 3/1 and 5/0 respectively.

## Different weights

Below, a mixed unit has at least one unlike eligible pair under the indicated rule. The first column counts all admitted panels of the stated population in such units. In X the population includes both splits. The next column restricts numerator and denominator to panels with at least one eligible partner. The next two count units with any difference and unlike pairs. The last gives each pair-bearing unit equal weight by averaging its unlike fraction.

|Domain and field|Panels in mixed units|With partners|Mixed units|Unlike pairs|Equal unit|
|---|---:|---:|---:|---:|---:|
|Within T I or HLI|4/87|4/87|2/34|2/81|1/17|
|Within V I or HLI|0/51|0/50|0/23|0/33|0|
|Within X I or HLI|4/138|4/62|1/15|2/64|1/30|
|Within all I or HLI|6/138|6/137|2/42|4/178|1/28|
|Between T H or L|18/87|18/79|2/10|40/228|5/39|
|Between T I|20/87|20/79|3/10|18/228|19/120|
|Between T HLI|38/87|38/79|5/10|58/228|149/520|
|Between V any|0/51|0/42|0/7|0/88|0|
|Between X H or L|41/138|39/124|5/12|42/308|13/40|
|Between X I|35/138|31/124|4/12|14/308|97/504|
|Between X HLI|73/138|67/124|8/12|54/308|547/1260|
|Between all H or L|41/138|41/138|5/13|82/624|37/130|
|Between all I|35/138|35/138|4/13|32/624|197/1092|
|Between all HLI|73/138|73/138|8/13|112/624|163/420|

Within sheet H and L use the same denominators as I with every numerator zero. Split-specific maxima are separate allocations and must not be added to X. With unrestricted ends on one sheet the maximum is floor(n/2). Between sheets also cap by n minus the largest sheet. Pairing from two largest remaining sheets until exhausted attains the cap (if a majority exists pair each outsider to it, otherwise this preserves balance up to rounding). For X cap by the smaller split instead of floor(n/2). With same-sheet X all T can match all V in that unit. Between sheets, neighbors of a T subset on multiple sheets include every V. Those on one sheet can reach every V outside it. The resulting bipartite matching bound is the smaller split or the total off the largest sheet, whichever is less. These are capacities for **any** comparison in that domain. Range inheritance alone can repeat a hand category. These counts do not certify independent leaves, people or observations.

[Arithmetic](../../tools/profile_pairs.py) · [independent check](../../tools/check_profile_pairs.py). Run `python -I -B -S tools/profile_pairs.py` and `python -I -B -S tools/check_profile_pairs.py published`. Cross-products and complements agree. Exhaustive matching on invented tokens verified 243 split allocations and uneven fixtures. Empty or absent opportunities give undefined equal means.
