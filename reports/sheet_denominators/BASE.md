_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# E2448 coverage audit · A and B


## A · Scope and sums


Subtract the retained vector from the original after each deletion. Every change is nonnegative, with some positive entry. A profile missing from a retained vector has lost all its panels. Within each scope the sheet losses sum to the initial vector and so do the gathering losses. The catalogue's nested unit keys give the same gathering totals by summing sheet contributions. Unit-count complements also agree. At each level the TRAIN and released VAL key union matches development. A complete split summary permits zero contribution on an unrepresented unit. A missing deletion from an expected partition is an error. The independent check uses scalar margins and cross-products, tests empty and missing blocks and 80 small artificial count vectors. Initially an artificial explicit zero cell inflated the number of categories in the first implementation. Fixed before acceptance. Published positive cells were unaffected.

|Scope|Panels|Groups|Sheets|Gatherings|Profiles|Sheet × profile incidences|Gathering × profile incidences|
|---|---:|---:|---:|---:|---:|---:|---:|
|TRAIN|87|41|34|13|9|36|18|
|Released VAL|51|26|24|12|4|24|12|
|Combined|138|67|43|13|10|45|21|

The [decision](../E2448_ATTRIBUTION_SUPPORT_DECISION.md) excludes 8 panels without an assigned hand and another 23 without an admitted stratum, 169 − 31 = 138. No conflicting multiple profiles per admitted panel. Original coverage was 74 groups and 48 catalogued sheets. Do not transfer the selected result to the other groups, sheets or excluded panels. H (hand) levels 1,2,3,5, L (variety) A,B and I (illustration) B,H,P,S,T. Counts for each HLI profile are panels/sheets.

|Scope|1AH|1AP|1AT|2BB|2BH|2BT|3AS|3BH|3BS|5BH|
|---|---|---|---|---|---|---|---|---|---|---|
|TRAIN|43/18|10/3|1/1|7/4|8/3|1/1|2/1|4/1|11/4|0/0|
|VAL|36/17|0/0|0/0|4/2|0/0|0/0|0/0|0/0|10/4|1/1|
|Combined|79/23|10/3|1/1|11/5|8/3|1/1|2/1|4/1|21/6|1/1|

Panels add. Distinct units require subtraction of overlap. The splits share 15 sheets (32 TRAIN and 30 VAL panels), 12 gatherings (79 and 51 panels), 3 profiles, 15 sheet-profile memberships and 9 gathering-profile memberships. TRAIN alone covers 19 sheets and one gathering, VAL alone 9 sheets and no gathering. TRAIN lacks H5 and VAL lacks illustration P and T. Neither split adds an unlisted hand, section or variety. A deletion can eliminate an entire category only when it occurs on exactly one unit. The reader's loss fields give represented categories, total incidences and such single-carrier labels. Across all, one hand, no variety or illustration and five profiles have one sheet. For gatherings the corresponding counts are 1,0,1,7. A single sheet can contribute multiple panels to one of those labels.

## B · Actual replication

Histograms give size × number of units. `overlap.joint` gives every (TRAIN panels, VAL panels, multiplicity) and `overlap.gathering.by_sheets` gives (TRAIN sheets, VAL sheets, union sheets, multiplicity). Zero contributions here mean the other split represents the unit.

|Scope|Panels per sheet|Panels per gathering|Sheets per gathering|
|---|---|---|---|
|TRAIN|2×24, 3×1, 4×9|2×2, 4×2, 6×3, 8×3, 10×1, 11×1, 12×1|1×3, 2×3, 3×3, 4×4|
|VAL|1×1, 2×21, 4×2|1×1, 2×4, 4×2, 6×4, 10×1|1×5, 2×3, 3×3, 4×1|
|Combined|1×1, 2×16, 3×1, 4×24, 6×1|3×1, 6×1, 8×4, 10×2, 12×2, 16×2, 21×1|2×4, 3×4, 4×3, 5×1, 6×1|

Shared sheets have split sizes (2,2) fourteen times and (4,2) once. For each factor below the numerator is units with **multiple** levels, denominator units with ≥2 panels. Subtract for units with one level. Add the singleton only for a count of occupied single-level units, never for evidence of agreement.

|Scope and unit|H|L|I|HLI|Panels on repeated units|
|---|---|---|---|---|---|
|TRAIN sheet|0/34|0/34|2/34|2/34|87/87|
|VAL sheet|0/23|0/23|0/23|0/23|50/51|
|Combined sheet|0/42|0/42|2/42|2/42|137/138|
|TRAIN gathering|2/13|2/13|3/13|5/13|87/87|
|VAL gathering|0/11|0/11|0/11|0/11|50/51|
|Combined gathering|5/13|5/13|4/13|8/13|138/138|

The only two mixed sheet profiles, 1AH with 1AT and 2BB with 2BT, already occur within TRAIN. Each varies on I alone. Hand and variety differences inside a gathering therefore occur only across sheets. The [source ledger](../attribution/SOURCES.md) describes range assignment with exceptions, inheritance and exclusions. Multiple panels can carry the same inherited assignment without separate examinations. All unit references here and below mean **catalogued** units.
