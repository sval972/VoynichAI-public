_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# Which addresses survive the graphic comparison?


**Selection explains the apparent change.** The published headline totals and selected agreement were known beforehand. Only one of eleven IT-only addresses supplied two usable strings. They differed. Nine of twelve ZL-only addresses supplied two, eight of which matched. No missing comparison was classified as unequal.

|Addresses|IT only|ZL only|Both|Total|
|---|---:|---:|---:|---:|
|Marked in either edition|11|12|365|388|
|Two usable strings|1|9|235|245|
|Valid and same letters|0|8|171|179|
|Also marked in both|0|0|171|171|
|Also exactly one each|0|0|143|143|

ZL presence given IT and the reverse were 365/376 and 365/377 in the union, then 171/171 and 171/179 after selection. The shared majority makes both recurrence rates high even when only one direction of discrepancy survives. Neither edition supplies truth. Neither-marked addresses never entered, so absolute rates on ordinary addresses, negative agreement and overall agreement there are unavailable. The 143/143 published exact index result describes only the last row. Of 297 initial single/single, 154 failed admission. The other 28 admitted both-marked addresses had multiplicities 1/2, 2/1, 2/2 in counts 1, 3, 24 (2 means at least two). No matching of multiple fields or zero index for absence.

## Accounting

[Permission and field definitions](../letter_site/MNO.md) · [earlier table](../letter_site/P.md) · [admission check](../graphic_site/AB.md). The [audit](../../tools/editorial_selection_audit.py) pins O.json to SHA-256 `19f660e0e7aef3960db5ae2dcc6ea19efc72363fb05a2b77d11a20bfaf0de57a`. Static letter_marks.py lines 19–65, 87–106 and graphic_mask.py lines 44–105 agree on the relevant logic. No previous program imported or run. Ordinary marked union includes either recorded marker type, even on rejected rows. Each edition keeps only the first of integrity (invalid, locator, linked or truncated), vertical, annotation, paragraph, invalid letter and placement. An edition failure gives no erased string. Combined order is missing partner or incompatible address, IT problem, ZL problem, then inequality only with both strings available. Address compatibility alone does not determine letter equality. No missing or mapping failures occurred. Hidden lower-priority defects are unknown.

|Presence|IT integrity|IT letter|ZL integrity|ZL annotation|ZL letter|Unequal|Admitted|
|---|---:|---:|---:|---:|---:|---:|---:|
|IT only|0|8|0|0|2|1|0|
|ZL only|0|0|0|1|2|1|8|
|Both|14|6|0|5|105|64|171|
|First rule|14|14|0|6|109|66|179|
|All recorded (overlap)|14|14|14|6|123|66|179|

ZL flags alone cover all 143 unassessable addresses (14+6+123). All 28 IT flags coincide with a ZL flag, including eight letter/letter in IT-only. With ZL first, all 143 would be assigned to ZL, with no effect on admission. Subtracting first counts from ZL flags gives 14 integrity and 14 letter overlaps. Given sheet-level flag margins, 13–14 integrity/integrity and 13–14 letter/letter overlaps are attainable. Only q2-3 allows either a diagonal 1,1 or off-diagonal 1,1 in its two-by-two overlap table. Each mixed direction is then 0 or 1 together. This is a bound given those margins, without inferring unobserved joint histories.

Hypothetically completing unavailable comparisons either way gives 0–10 IT-only and 8–11 ZL-only equalities. The possible IT minus ZL contrast runs from −11 to +2. These are latent possibilities only. Actual failures stand.

## Weight and composition

The entries below are percentages of marked addresses within the indicated panel, averaged over defined units. Signed means IT-only minus ZL-only.

|Panel|Weight|Either one-sided|Signed|Units containing any|
|---|---|---:|---:|---:|
|Union|Address|5.928|−0.258|23/388 addresses|
||Sheet|10.760|−5.925|7/35|
||Gathering|11.432|−2.701|4/14|
||Split|4.872|−0.345|2/2|
|Admitted|Address|4.469|−4.469|8/179 addresses|
||Sheet|10.556|−10.556|5/30|
||Gathering|9.635|−9.635|3/12|
||Split|3.855|−3.855|2/2|

TRAIN went from 11/11 (IT-only/ZL-only counts on 243) to 0/7 on 113. VAL went from 0/1 on 145 to 0/1 on 66. All IT-only came from q19-2, 11/13 there but 11/23 of all discrepancies. Gathering q13 contributed 8/23, then 5/8 despite 5/5 locally. No admitted denominator in q13-5, q14-1, q15-2, q19-2, q8-1 or gatherings q8, q14. Defined zeros count. The catalogued units and splits are descriptive partitions.

IT-only/ZL-only ratios went from 11/12 to 0/8. In union omissions the signed count was positive/zero/negative for 2/4/29 sheet deletions, 2/1/11 gathering deletions and 0/1/1 split deletions. Removing q13 or q3 reverses it. Every corresponding admitted remainder is negative. The CSV reports all fractions, contributions and ratios (NA for zero divisor). Counters reconcile by multiplicity, presence, quality, split, sheet, gathering and all complements. Distinct physical-unit counts are not additive when units span categories.

## Limits of the margins and of the history

Only ZL has spacing doubt in these margins. Gathering tables supply union direction and quality totals separately. Given n, direction count a and doubt b, their intersection ranges from max(0,a+b−n) to min(a,b). Fill the direction group last or first with the b doubts to attain these. Locally the ranges are 6–11 IT-only in q19, 2–3, 0–3, 0–1 ZL-only in q13, q3, q4. But the published quality tables fix nine and two respectively. The sole joint solution is 9 and (2,0,0). The complementary doubtful both-marked counts in those four gatherings are 4,1,12,25. Admitted quality minus admitted both quality gives one doubtful ZL-only in q13, zero elsewhere. Grand headline counts alone lose all these constraints. No assignment to addresses is required.

Inventions use two four-bit observation vectors. Independent identical entries 1110,1110 and a shared check copying the first over 1101 both end in 1110,1110. Accepting every doubtful case turns definite 1001 plus doubtful 0110 into 1111. With identity review, pre-conversion 1111,1101 and 1110,1111 have opposite coverage rankings. Suppression of the unsupported symbol in either yields exactly 1110,1101. A complete conversion ledger showing one loss in the first edition and none in the second distinguishes them. A family-wide replacement can suppress many indications at once.

Changed-row identifiers alone lack direction. Complete additions and losses by edition recover initial totals but generally not overlap. A random pre-edit snapshot provides partial evidence with sampling uncertainty. A frozen complete keyed snapshot establishes initial co-presence. Distinguishing shared checking from independent entry additionally needs independent acquisition records, version-specific field rules and an exhaustive transition log through export. Unlogged edits remain a rival. See [revision trail](../collation_audit/REVISION_TRAIL_20261223.md).

Replay `python -I -B -S tools/editorial_selection_audit.py` from project root. Tests include exhaustive tiny margins with empty classes, reversal, duplicate rejection, multiplicity, filtering, a zero-discrepancy unit and histories. Add `--save` only to regenerate this audit CSV.

**Suggested wording.** Of 388 addresses marked by either edition, 11 were IT-only and 12 ZL-only. Among 179 valid pairs with identical letters, zero were IT-only and eight ZL-only. The difference reflects which addresses could be compared and cannot establish who introduced or omitted a mark.
