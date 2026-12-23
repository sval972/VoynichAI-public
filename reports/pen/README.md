_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# Can software find the right two bodies before comparing their separation?


**Stop before any manuscript measurement.** Both instruments missed the clean location requirement. Wrong queries could attract confident matches, and damage could hide the larger gap. Even a successful instrument here would still lack an independent manuscript reference. No reader, new study, sample selection or native gap data.

## What changed since 21 December?

* The [earlier synthetic pass](../BLIND_LOCATION_FEASIBILITY.md) supplied the print templates and row number. The [whole-row proposal](../WHOLE_ROW_FEASIBILITY.md) had at most 23 disjoint pairs against 25 required, in a different population. Neither result validates a locator learned from other hands.
* [I · Opportunity](../ink_stock/capacity.md). The pre-outcome IT frame has 530 pairs in 151 strings. At most 141 pairs avoid line reuse and 20 avoid sheet reuse, even 20 with distinct strings. The old 100 and 16 apply only to the previously confirmed subset. No such filter here. Of 433 pairs with two catalogue references, at most 17 avoid sheet reuse. **Zero pairs have an independently established body address in this evidence.**
* [J–L · Frozen rules](PLAN.md), commit cc5ae15647. In 40 held books, each instrument learned from 18 strips of unspaced labels and drawings made by different synthetic hands. Both retained all 720 training rows and all 12 classes. Each independently searched the same shuffled pages for eight signs. A inferred boundaries with a dynamic program on visual columns. B matched silhouettes to examples from uninterrupted runs. Neither received boxes, spacings, page names or the other instrument's findings. The separate row-number diagnostic supplied no seam. Hidden-key replacement and input reordering preserved predictions. The interface check covers code paths on inventions only. Shared rendering conventions and a common alphabet could still favor both.

## What went wrong?

[All conditions, uncertainty and denominators](table.md) · [Errors and agreement](summary.json) · Measurement detail. Count 40 independent books per condition, two related pages per book. A localization requires a correct row and at least half intersection over union for **each** of the eight intervals. A refusal never improves the rate by shrinking the denominator.

|Check|A|B|Requirement per instrument|
|---|---:|---:|---|
|Clean locations|60/80|69/80|≥72|
|Clean ordered differences|30/40|34/40|≥32|
|More variable hand, locations|25/80|38/80|≥64|
|Curved rows, locations|18/80|5/80|≥64|
|Touching signs, locations|0/80|0/80|≥64|
|False locations on unrelated absent queries|0/80|0/80|≤4|
|False locations on similar wrong queries|13/80|26/80|≤4|
|False locations on exact duplicates|6/80|1/80|≤4|

Of 5,104 real rows **in the simulation**, band failures occurred on the 329 curved ones. In order of omitted, split, merged and extra bands, straight projection gave 4, 0, 2, 24, A gave 5, 4, 3, 10 and B gave 9, 0, 0, 20. Counts can overlap. Knowing the row ordinal helped on seven-of-eight decoys (19→64 and 11→75 correct out of 80), yet left touching at zero. Damage on the wider side reduced correct locations from 32 to 4 and 38 to 2 out of 40. Selecting easy readings could select on direction.

Among 1,040 unique pages A localized 503, refused 483, marked 53 ambiguous and picked one wrong row. B localized 587, refused 388 and marked 65 ambiguous. Even within the successes the signed central separation was exact on 322 and 521, and the normalized separation on only 165 and 447. On clean successes those ratios were exact on 14/60 and 55/69. Finding the passage is a weaker achievement than recovering its geometry.

|First paired outcome across all conditions|A|B|
|---|---:|---:|
|No unique target, correctly withheld|105|100|
|No unique target, at least one false localization|15|20|
|No match on a unique pair|279|242|
|Ambiguous|32|37|
|Wrong row|1|0|
|Wrong copy, wrong neighbors, other extent error or invalid scale after localization, each|0|0|
|Tie|62|39|
|False direction on a true tie|0|14|
|Reversed strict direction|0|0|
|Correct strict direction including scale diagnostic|146|188|
|Total|640|640|

Across the ten strong conditions, 115 and 151 of 400 comparisons succeeded. Each condition had its own gate. Both gave locations together on 431 pages, with central edges within two units on 428, of which 416 were both right. Of 122 shared strict directions, 119 were correct. The other three were on queries with no true match. These high conditional rates overlook most offered cases.

## Why the width definition matters

* A signed distance can be negative. Stray ink interrupted the longest blank on all 80 dirt cases, even with known ownership. Ordering succeeded in only 2 and 18 of 40. An ambiguous stroke in a separate fixture allows distances 5 and 2 against a comparator of 4 on the same observed array.
* The reference is the median of six other distances. In touching pairs all 40 true centers grew, yet 40 individual reference medians were nonpositive and 25 pairs had an undefined ratio. At most 15/40 could meet a 32/40 screen even under perfect localization. This is a defect of the fixed challenge and measure together. All cases remain counted. Both methods also failed independently on clean and similar wrong queries.
* At center 4, changing the six neighbors from 2 to 6 changes the ratio from 2 to 2/3. One outlier among six identical references leaves the median unchanged. With varied references a single change can move the middle ranks. In the scale condition the center grew 4→5 while the references grew 2→6. All 40 true ratios decreased. A and B recovered 31 and 37 decreases. These reversals arise from division by the reference.
* Doubling the whole line preserves the true ratio. A returned 28 ties and withheld 12. B returned five ties, 14 spurious directions and 21 failures. Identical pairs produced 34 ties and six failures each. Mirrored practice inputs with reversed queries yielded refusals on all 32 pages per instrument. Orientation must be known. A simple center cover still leaks displacement through the suffix.

## What evidence is missing?

[M · Documentation](documentation.md) found no certified second path to stroke ownership. The earlier word boxes, letter maps, shared photographs and editorial history cannot validate neighboring bodies independently. [N · Error budgets](../ink_stock/risk.md) show that one wrong site can affect 71 pairs. [Sign calculations](../ink_stock/README.md) keep the fixed eligible denominator, stop below 14 eligible or above two disagreements, and show how conditioning on agreement can inflate apparent success. [O · Editorial alternatives](../ink_stock/editorial.md) rule out one deterministic monotone scale under fixed thresholds on the printed table. Both inheritance and noisy shared information can reproduce it.

[P · Inactive custody draft and mock receipts](custody.md) demonstrate separate keys, sign reversal, partial delivery, corruption and an inherited wrong direction. Before reconsideration one would need independent, rights-cleared identification of the adjacent bodies on complete difficult and easy rows, including failures and nonmatches, a trustworthy hand-separated validation sample, eligibility independent of the width, and reliable instruments on a separately authorized benchmark. None is established. No interpretation of true manuscript gaps follows.

## Read-only verification

