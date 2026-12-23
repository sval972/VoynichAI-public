_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2414 | Recorded breaks did not show the predicted drop in exact word returns

21 December 2026 · exploratory development study · closed

**Decision.** Neither reading showed the required advantage for words in the same recorded paragraph. IT averaged **0.75 fewer** and ZL **3.00 fewer** exact matches per 1,000 opportunities there than across a break. Both ranges under sheet resampling include zero. A control based on layout alone also passed far too often. Keep these estimates descriptive. No proposal for a new boundary test, change to ratings, claim about meaning or exclusion of paragraph structure.

## What was compared

For a center line we compared the lines two records earlier and two later on that side. Exactly one of the four joins had a compatible paragraph mark, so only one flank was in the same recorded paragraph. The intervening lines supplied only geometry. The center and each flank needed two intact interior tokens after stripping each original first and last slot. No deduplication or closing gaps. [Admission before counting](../experiments/PARAGRAPH_DISTANCE_OPPORTUNITY.md) · [registration](../experiments/E2414_PARAGRAPH_DISTANCE.md) · [control lock](../experiments/E2414_CONTROL_LOCK.md).

A match is an equal spelling across two lines. If a word occurs twice on each, it gives four matches. Each window compares two proportions using the separate products of line sizes as denominators. We averaged within sheets, then across sheets with equal weight in each direction, then equally across the two directions. Positive values mean more returns without crossing the mark. A direction is named for the flank **inside** the paragraph.

|Reading and flank|Windows / sheets|Within hits / pairs|Across hits / pairs|Within per 1,000|Across per 1,000|Difference|Sheet resampling range|
|---|---:|---:|---:|---:|---:|---:|---:|
|IT earlier|441 / 36|187 / 22,679|205 / 21,984|8.670|12.238|−3.568|−10.728 to +2.683|
|IT later|429 / 32|213 / 24,590|207 / 26,225|10.629|8.568|+2.061|−3.140 to +7.622|
|IT balanced|870 / 38|400 / 47,269|412 / 48,209|9.649|10.403|−0.754|−5.848 to +3.928|
|ZL earlier|396 / 32|128 / 16,025|143 / 15,644|8.856|12.593|−3.737|−12.598 to +5.038|
|ZL later|379 / 27|152 / 16,942|150 / 18,400|11.797|14.062|−2.265|−10.675 to +5.244|
|ZL balanced|775 / 34|280 / 32,967|293 / 34,044|10.326|13.327|−3.001|−10.090 to +3.161|

Counts show actual comparisons, including repeated uses of a row. They do not weight the primary estimate. Pooling token pairs directly gives −0.084 and −0.113 per 1,000. Sheets with many available pairs then have much greater influence. The ranges use 4,000 draws of entire sheets with both directions kept together, at the 2.5th and 97.5th percentiles. All draws and omissions retained both directions. Related sheets can still be dependent. There is no sign-flip test or assumption that marks could be freely swapped.

The complete receipt includes every sheet and omission. Dropping one sheet gave −1.667 to +0.694 in IT (two positive omissions of 38) and −4.405 to −1.140 in ZL (none of 34). Both missed the +1 threshold, the requirement of two positive directions and the omission requirement. In the single shared-location check, 728 windows on 34 sheets gave −4.001 IT and −3.464 ZL. The two readings are dependent measurements.

**Unequal neighbors** one insertion, deletion or substitution apart gave earlier / later / balanced differences of +1.532 / −1.677 / −0.072 in IT and +3.900 / +5.266 / +4.583 in ZL. Raw within / across counts were 1,482 / 1,357 and 1,047 / 958 over the same opportunity denominators. This descriptive decomposition cannot rescue the exact screen. The readings also lose very different numbers of uncertain positions.

## Why this comparison cannot identify a historical paragraph

* [Controls](paragraph_distance/controls.md) preceded manuscript comparison. The planted vocabulary reset passed jointly 17/20 times. So did **19/20** draws governed only by line widths, position and line roles. Drift gave 2/20 and copying across marks 1/20. The limit for each rival was one. Matching distance and center still leaves unequal opening and closing roles. This specific geometry trap demonstrates a failure of discrimination without estimating its real prevalence.
* In Farmer's 688 recipe directions, the real divisions gave +0.226 per thousand with conflicting directions. Shifting marks by one line gave −6.137. That shift put most breaks after full-width rows and changed the eligible windows. It cannot isolate subject changes.
* [Mark provenance, split, exclusions and placement](paragraph_distance/provenance.md) show 26 usable disagreements on 18 sides. All 728 shared windows agree on where the break is. The shared check therefore loses every such disagreement. Independent layout evidence and editorial histories would be needed to distinguish a change in word use from how the pages were recorded.

## Reproducibility and scope

The count-only inventory preceded registration at bb14fa0318. The method lock was 363101cb85. A [filename collision](paragraph_distance/write_failure.md) prevented saving the geometry-control receipt. Exclusive output preserved the input and failed start. A [separate routing correction](../tools/paragraph_distance_receipts.py) at 6131a5e31a replayed the same invented draws with a distinct output name. Drift already failed. No change in seeds, admissions, outcome or criteria. All control findings were saved at 0e88c53472 before the single descriptive comparison. [Independent replay](../tools/paragraph_distance_audit.py) reconstructed the windows, counted pairs directly and checked weighting, omissions and joint resampling. [Read-only checks](../tools/check_paragraph_receipts.py) use saved aggregates.

