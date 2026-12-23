_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# Does a second panel add a second group?


### A–B · Unit definitions and losses

The [conjugate report, opening two paragraphs](../CONJUGATE_SHEET_SPLIT_FEASIBILITY.md) gives 58 nominal positions, 48 eligible, with 27 two-leaf and 21 single-leaf sheets. Leave the other ten outside. Thus 75 eligible numbered leaves. Of ten two-TRAIN-leaf sheets one represents one combined group, so nine have two groups. Both VAL/VAL sheets and all 15 TRAIN/VAL sheets represent two groups. Folded panels stay with their assigned leaf. On these assumptions every group belongs to one sheet and at most two groups contribute to one sheet. Otherwise subtracting sheet totals from group totals measures only net excess and the following identities would not hold.

|State|TT|VV|TV|One T|One V|Groups T,V|Sheets T,V,union|
|---|---:|---:|---:|---:|---:|---|---|
|Eligible|9|2|15|14|8|47,27|38,25,48|
|Admitted|7|2|15|12|7|41,26|34,24,43|

Each row counts **groups**, so One T initially includes the combined group. Split group excess over that split's sheet count gives TT or VV. T and V sheet totals minus union gives TV. Only 24 of 43 represented sheets have two groups, including nine confined to one split. Of 19 one-group sheets, 18 have repeated panels, 12 T and six V. One V singleton remains. No exception or combined group located.

**Loss ledger.** Seven groups disappear across five lost sheets. If a two-group sheet disappears entirely count it as x. Then 2−x such sheets lose just one group, and 5−x single-group sheets disappear. Grand totals force this coupling with x=0,1,2. They do not determine which split contracts. With the initial type margins and the grand final counts, the [flow program](../../tools/profile_groups.py) admits 144 aggregate transition vectors, including 0–7 lost groups in either split and 13–15 TV survivors. Impose six T and one V group losses. Fifteen transitions remain with final sheet totals (T,V,TV) of (32,24,13), (32,25,14), (33,24,14), (33,25,15) or (34,24,15). Adding TV alone still allows two split-size patterns. Adding both split sheet totals fixes TV by inclusion-exclusion and fixes the final type row. No unique path follows.

All 15 shared sheets remain shared, both VV remain, and the lost V group was single. The remaining possibilities, each feasible, are (lost TT, TT reduced to T, lost single T, lost single V) = **(0,2,4,1), (1,1,3,1), (2,0,2,1)**. A loss in one split cannot remove representation by the other. Before imposing these margins a TV sheet could lose shared status by loss to either. No use of hand exceptions to locate losses.

### C–D · What a pair can compare

For two groups with m and n panels the cross-group count is mn and the maximum without panel reuse is min(m,n). The 14 shared sheets with 2+2 and one with 4+2 establish 64 pairs, at most 30 disjoint, on 15 sheets in eight gatherings. No single-split pair is forced individually. Nevertheless, seven T-only sheets and two V-only sheets must each supply at least one cross-group pair.

|Source|Sizes of possible carriers|Pairs|Without panel reuse|One per sheet|
|---|---|---:|---:|---:|
|T only|10 size two, one three, eight four|7–28|7–14|7|
|V only|six size two, two four, singleton ineligible|2–8|2–4|2|
|Cross plus both|Disjoint carrier classes|73–100|39–48|24|

Lower witnesses use two-panel units for all nine additional comparisons. Upper witnesses use balanced fours, each contributing four potential pairs and two disjoint. Neither can improve under the observed sizes. At most one per gathering gives **8–13** using the additional anonymous nested occupancy margins. The eight already covered contain enough potential T-only and V-only sheets for all nine extras. Each of the five uncovered has a candidate T-only sheet, so one can cover each and use two more T and two V from covered gatherings. These objectives are separate. Forcing two panels per group cannot explain the totals even before checking subgroup structure (134 vs 138, 82 vs 87 in T, 52 vs 51 in V). A split with an odd total already contradicts the shortcut. This does not impute the reason.

**Factor constraints.** A group can carry different I. Consequently the labelled counts alone do not reduce the ranges above. Restricted to the published multiplicities, the two mixed sheets have (T,V) counts (2,2) and (2,0), each with one T-internal unlike pair. The shared one has two additional unlike cross-split pairs. Thus one sheet necessarily provides two between-group differences and one within-group difference. On the T-only sheet the sole difference can be either within or between. In total one or two sheets supply 2 or 3 between-group unlike pairs and 2 or 1 within-group unlike pairs respectively. They differ by I alone. Neither H nor L differs.

|T-only mixed carrier|Between-group differences|Possible total pairs|Possible disjoint maxima|Rate among all potential between-group pairs|
|---|---:|---:|---:|---|
|One group|2|73–100|39–48|2/100 to 2/73|
|Two groups|3|73–97|39–47|3/97 to 3/73|

These endpoints are simultaneous for each row. Include or omit the distinguished size-two band when choosing seven T-only pairs. Inclusion replaces one balanced four at the upper extreme and costs three potential pairs. The other nine ordinary size-two T-only units suffice at the lower extreme. Actual attainable rates use integer denominators only. No label reassignment. No rate exists if no distinct-group pair exists in a subpopulation.

### E–F · Interpretation and checks

The [assignment history](../attribution/SOURCES.md) includes ranges and side exceptions. Four invented panels in two groups could inherit a single range declaration. Identical margins arise if two observers each independently viewed all four and agreed. A dated ledger of source decisions linking each assessment to observer, date, material seen and any copied declaration would separate those explanations. Group counts cannot.

