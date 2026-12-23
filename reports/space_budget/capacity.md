# How many comparisons can avoid one another?

C3–4. Degree distributions · [Graph checker](../../tools/sp_capacity.py) · Adjacent leaf selections and all losses · [Two enumerators](../../tools/sp_visual.py). Counts only, 22 December 2026.

Collapse repeated edges by the unit to be spared. Count an offer within one unit once against it, representing it by an edge to a private dummy. Address keys include study, reading, level and side plus original row where applicable. A feasible matching and a separately checked odd-component upper bound agree, including exhaustive graphs up to four vertices with duplicate edges and self-loops. Holes do not become neighbors. Opposite faces remain different lines even at the same number.

| Frame | Offers | Disjoint lines / sheets / gatherings | Most incident on one line / sheet / gathering |
|---|---:|---:|---:|
| E2435 IT |980|513 / 42 / 13|8 / 123 / 498|
| E2435 ZL |413|254 / 34 / 13|6 / 65 / 231|
| E2438 IT |552|107 / 12 / 5|50 / 196 / 393|
| E2438 ZL |320|61 / 10 / 6|32 / 154 / 252|
| E2441 IT |522|104 / 12 / 5|49 / 171 / 364|
| E2441 ZL |213|47 / 7 / 4|24 / 80 / 162|

Only authorized masks entered. In E2435 every offer is within one sheet. In E2441 opposite sheets still share a gathering in 494/211 cases. The largest reductions occur when requiring different gatherings. These upper limits on mutually disjoint comparisons are neither effective sample sizes nor error probabilities.

For E2427 the earlier frame contains text. Use the [published record](../E2427_REPEATED_DIVISIONS_DECISION.md) only. 530 edges have 627 incident sites, maximum site degree 71, 459 lines, 43 sheets and 16 gatherings. The 276 confirmed edges alone have published maxima 115 sites, 100 lines and 16 sheets (pairs in each case). Thus full line and sheet matching sizes lie in 100–229 and 16–21, respectively. Gathering packing is at most 16, and at least one. Even the 335 cross-gathering offers permit at most eight with no gathering reuse. No reconstructed labels or reuse of that subset as a fresh result.

## Adjacent leaves with complete faces

Start from the pinned 80 individual herbal sides on 25 sheets in eight gatherings, retaining original labels and the verified position counts in the earlier link roster. Require consecutive numbers and identical gathering, hand, section and variety, all four addresses and usable positions in both readings. Never bridge a removed face. For each loss recompute the largest subset using a sheet at most once, even when one link uses two sides of each of two leaves on just one sheet. The 18 links span 25 leaves and 15 sheets, seven gatherings. Nine links meet ten positions per side and reading. Exhaustive subsets and a take-or-skip recursion agree on 7,680 feasible sets including empty. Exactly 160 survive the ten-position intersection. Per-loss counts by size and gathering tail grids are saved.

| Loss over original universe | Maximum surviving links × number of losses | Also require ten |
|---|---|---|
| None |9|6|
| One of 80 sides |8×22, 9×58|5×18, 6×62|
| One of 25 sheets |8×11, 9×14|5×7, 6×18|
| One of eight gatherings |7×2, 8×5, 9×1|4×1, 5×4, 6×3|
| One sheet and a different gathering, 175 cases |6×16, 7×76, 8×70, 9×13|3×5, 4×39, 5×85, 6×46|

Under ideal fair independent gathering signs the smallest inclusive one-sided tail with g surviving and t tied is 2^(t−g), including 1 if all tie. At least five informative gatherings are necessary for .05. With one gathering lost the broad roster still has six or seven, so can tolerate one or two ties in principle. The ten-position intersection starts with only five. Losing any contributing gathering makes .05 impossible even without ties. Combined losses leave five to seven broad or three to five restricted. No observed signs, images or guarantee of exchangeability.
