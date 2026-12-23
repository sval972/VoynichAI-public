# E2434 | Do internal p and f help locate a recorded paragraph break?

22 December 2026 · Exploratory development · Closed

**Retire this predictor.** Given the preceding row’s length, the present initial and other layout information, adding internal p/f counts improved IT by about a quarter of the required amount. It made ZL worse. On the rows shared by the two readings both forecasts got worse. The procedure also missed six of twenty strong planted signals in ZL. There is no basis here for an independent localization proposal or for ruling out a weaker association.

[Prior work and admission](../experiments/JOIN_INTERIOR_SUPPORT.md) · [Frozen comparison](../experiments/E2434_INTERIOR.md) · [All checks, subsets, missing categories and losses](recurring/B.md) · [Read-only restart](recurring/README.md)

## What was predicted

For every qualifying pair of successive ordinary rows x and y, predict whether the transcription records a break before y. Include terminal rows, and rows without any internal tall letters. Never supply the number of marks to place. Earlier work ranked positions with that number supplied or compared selected opening lines. This study assessed the probability assigned to each recorded answer, withholding entire gatherings at a time. Both editions draw on related editorial evidence.

Both logistic models knew the hand, section, variety, row class, y initial and edge widths, widths and segment counts of both rows, doubtful divisions, relative length, and the number and presence of internal p/f/k/t sites in y. Count every occurrence on an interior segment with certain divisions on both sides. The second model added only p/f count, presence and share of those sites. No label, row or page number, passage metadata, A result or later row entered the predictor. Training used equal total weight per sheet, training-only scaling and category levels. Score each junction in bits, first average within sheet, then weight each sheet equally. Positive gain means lower loss.

|Reading|Junctions / breaks|Layout loss|Added loss|Gain|Fixed-fit sheet resampling range|Full refit outside gathering 20|
|---|---:|---:|---:|---:|---:|---:|
|IT|2,135 / 333|0.098545|0.096103|+0.002442|−0.007119 to +0.012381|+0.002817|
|ZL|1,283 / 208|0.057729|0.059103|−0.001373|−0.004733 to +0.001852|+0.000214|

Both missed +0.01. Gains were positive on 27/42 sheets and 8/13 gatherings in IT, 18/42 and 6/13 in ZL. With predictions fixed, the lowest gain after dropping a sheet or gathering was +0.000025 or +0.000222 in IT and −0.002183 or −0.001897 in ZL. All 42 ZL sheet omissions and 12 gathering omissions failed positivity. The 2,000 whole-sheet resamples keep the trained forecasts fixed. Shared training data, shared gatherings and repeated rows limit those ranges.

Shuffle counts only among equal opportunities on the same sheet. Of 1,403 movable IT and 708 ZL positions, 422–494 and 214–262 changed per shuffle. Including the original, 6/200 IT and 174/200 ZL gains reached the observed gain. No shuffled ties. IT alone cleared .05. Disruption also changes links to timing and content, so this is a comparative benchmark.

## Calibration and limits

The premeasurement controls used the actual layout and status, generating new p/f counts with the same number of opportunities. Neither the constant-rate nor the nonlinear shortening rival passed in any of 20 paired cases in either reading. A strong plant assigned rates of .65 at breaks and .025 elsewhere, plus a shared sheet shift of ±.015. IT detected 20/20, ZL and the joint rule 14/20, below 16. The 95% Wilson ranges for 0, 14 and 20 successes are 0–16%, 48–85% and 84–100%. All six ZL misses failed the size check and turned negative on omitting gathering 20 with forecasts fixed. One also failed after refitting without it. This was known before the single descriptive measurement.

* Across 1,274 common addresses, 1,268 agreed and six disagreed, three breaks each among those six. Common gains were −0.001570 IT and −0.001390 ZL. Even the agreement subset gave −0.000525 and −0.000735. The IT improvement depends on coverage.
* With the predictions fixed, choose either label at each disagreement. A location’s gain change is the difference between added and base log odds in bits times its sheet weight per junction. Choose the lower or upper value per location, first combining coefficients for a shared choice. Over the full rosters the exact IT range is +0.001909 to +0.002964 and ZL −0.002199 to −0.000448. Their shared-choice mean ranges from −0.000102 to +0.001215. Even favorable assignments miss the size threshold. This does not identify a better editor.
* Among recorded breaks alone the added model gained 0.083592 IT and 0.023595 ZL. Elsewhere it gained roughly zero IT and lost 0.000445 ZL. Subsets reweight sheets separately, so these figures cannot be combined by token totals. With no shortening there were just 14/1,300 and 4/773 breaks. Zero-opportunity losses can change because other coefficients are refitted.
* Hand 1 contributed 25 of 42 sheets in each view and +0.003545 IT and +0.000407 ZL to the main gains. Excluding all sheets carrying it from training gave −0.005792 and −0.012928 on that hand. Hand 3 had the most rows, 1,051 and 651, and contributed −0.003423 and −0.001930. Removing its sheets from training gave −0.024236 and +0.009652. Only hands 1, 2, 3 and 5 appeared. All four fits were supported, but their hand levels were absent from training by design, and other categories sometimes vanished with them. Hand 5 supplied only five IT and one ZL junctions.
* Across 76 IT and 55 ZL pages containing both statuses, ranking shortest x first earned 9,236.5/9,700 and 3,895/4,064 pair credits. Layout earned 9,645 and 4,050, adding p/f earned 9,640 and 4,047. Supplying the true page count **after** prediction gave expected correct placements of 279.17, 320 and 319 out of 333 IT, and 180, 202 and 203 out of 208 ZL. Half credit applies to tied pairs and uniform selection to cutoff ties. These pooled descriptive counts do not determine the decision.

The independent audit reconstructed fold designs and checked the score equations and held predictions, including the outside, hand and 398 disrupted comparisons. Separate calculations checked sheet weights, omissions, ranks and shared-label extremes. Synthetic tests included altered editorial flags, held-label substitution and deliberately corrupted coefficients. Exposure record and overlap accounting retain losses. Only released development groups contributed. No images or independent physical observations entered this work. Earlier closures and ratings stand.
