_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# Q · How many comparisons are available?


|Reading|Admitted rows|Centers|Offers|Literal contexts / cells|Incident rows / sheets / gatherings|Site / row / sheet / gathering matching|
|---|---:|---:|---:|---:|---:|---:|
|IT|1,365|53,412|27,086|2,208 / 2,635|1,107 / 38 / 12|4,851 / 498 / 17 / 5|
|ZL|563|20,667|6,137|730 / 858|419 / 35 / 12|1,437 / 170 / 16 / 5|
|IT excluding gathering 20|900|29,758|15,486|1,276 / 1,322|648 / 32 / 11|2,492 / 306 / 14 / 5|
|ZL excluding gathering 20|399|12,300|4,222|461 / 467|259 / 29 / 11|858 / 115 / 13 / 5|

Both exceed 200 offers, 50 contexts, 20 incident sheets, seven gatherings, 40 row-disjoint pairs and 20 offers outside gathering 20. A cell further matches hand, section and variety. The final packing column requires a distinct unit at every endpoint. Only 1,741 IT and 330 ZL pairs cross gatherings. Allowing a single gathering to supply both endpoints but no other pair gives 10 and 9, or 9 and 8 without gathering 20. A packing certificate is no sample selection.

## What the offer count hides

* Of 12,236 and 3,628 incident sites, 7,093 and 1,923 recur. Maximum site multiplicity is 61 and 29. There are 348,353 and 45,033 unordered pairs of offers sharing a site. Even different sites on one row can overlap in their eight letters (38,552 and 10,421 pairs of sites).
* With shorter row first the train/train, train/validation, validation/train and validation/validation counts are 9,442/5,123/8,598/3,923 and 2,377/1,151/1,824/785. Both are exposed development. The two views share 550 eligible row addresses, 20,086 possible offsets and 3,448 incident offsets. 5,409 offers coincide at both numerical addresses with the same orientation, 5,143 with both lengths equal across editions. Outside gathering 20 the corresponding offer counts are 3,837 and 3,682. No cross-edition letter comparison. Offsets can shift or refer to different letters.
* Across 2,978/2,979 ordinary records the first exclusions are quality 466/1,886, paragraph edge 987/437, stratum 98/42 and unresolved continuity 62/51. No remaining short stream. Of ZL's 851 spacing-only first losses, 472 have no additional *recorded* veto. Whole-line strictness can condition on decisions. The aggregate joint veto counts permit counting rows with a particular recorded obstruction or combination, without recovering excluded content. A short stream check ran only on otherwise admitted rows. These counts cannot restore recurrence or outcomes. After local equality and stratum matching, 24,187/5,620 comparisons reused a sheet and another 33,548/6,734 fell below eight letters difference.

## Checks and custody


From root, verify only with `python -I -B -S tools/length_audit.py verify` and `python -I -B -S tools/length_losses.py check`. Collection and count already completed. The separate [audit](../../tools/length_losses.py) covers orientation, split reconciliation and repeated sites. No measurement or registration.
