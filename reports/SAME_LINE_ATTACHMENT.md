_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# A layout effect alone passed the same-line test too often

21 December 2026 · Feasibility decision · **Stop before registration.** On each of two readings, two of twenty invented trials passed when only line position and the offered endings determined the answer. The fixed limit was one. This is a missed safeguard even though the average gain in that condition was negative. There is no result on the actual assignments.

## What could be tested

Given two words starting alike on the same line and two different preceding endings, would seeing the words’ second characters help recover which ending went where? The [prior comparison and selection](line_attachment/SELECTION.md) distinguish this supplied-choice question from whole spelling forecasts. Selection pins were committed before counting and [simulation rules](line_attachment/SIMULATION.md) and pins before fitting.

|Reading|Ordinary → strict → selected lines|All offers|Multiple offers on line|Second signs differ|Sheets|TRAIN / VAL selected|Held fold sizes|
|---|---|---:|---:|---:|---:|---|---|
|IT|2,978 → 2,512 → 1,845|5,728|1,334|699|46|1,189 / 656|395, 404, 345, 566, 135|
|ZL|2,979 → 1,093 → 731|2,154|507|257|45|472 / 259|138, 166, 132, 225, 70|

Both passed the 200-line, 100-difference, 15-sheet, 15-per-fold minima. Both span 16 gatherings, with 813 IT and 320 ZL selected lines in q20. Of disjoint candidate pairs, the first failing condition was short successor (9,586 / 2,524), different opening (40,051 / 14,223) or identical preceding ending (3,400 / 1,435). Complete counts by sheet, gathering, fold and original split.

## What broke

The fitted rule had to beat its base by at least 0.01 bits per choice, beat guessing and retain positive improvement after every single scored-sheet deletion. Each sheet had equal weight. The table averages twenty independent artificial label draws per condition and reading. Lower losses are better. Intervals are 95% Wilson intervals for the simulated call fraction on each fixed design.

|Reading|Invented answer rule|Base bits|With second sign|Gain|Calls / 20|Interval|
|---|---|---:|---:|---:|---:|---|
|IT|Coin|1.00480|1.00419|+0.00061|0|0–16%|
|IT|Layout|0.93104|0.93334|−0.00230|2|3–30%|
|IT|Planted|0.96069|0.90902|+0.05167|20|84–100%|
|ZL|Coin|1.00342|1.00346|−0.00004|0|0–16%|
|ZL|Layout|0.95514|0.95743|−0.00229|2|3–30%|
|ZL|Planted|0.96699|0.92330|+0.04369|18|70–97%|

The layout false calls were trials 0 and 4 in IT (gains 0.01374, 0.01736), 1 and 18 in ZL (0.01347, 0.02342), numbered from zero. Even their least favorable deletion gains were 0.01044, 0.01055, 0.00994 and 0.01834 respectively. In this rival, the base already includes the true interaction. The extra features have no population advantage conditional on it. Finite training, shrinkage and chance in held choices can all affect fitted comparisons. Omitting one sheet from a mean leaves shared fitted models intact. The twenty draws do not establish that the population false-call probability exceeds 5%. The specified rule failed on the specified checks.

The plant used the most common varying second character, t in both readings. Its interaction with y changed log odds by ±3 on only 185 IT lines on 39 sheets and 74 ZL lines on 21 sheets. Equal-sheet affected fractions were 10.26% and 8.37%. The expected gain for the **known** signal law over the **known** layout law was 0.07903 and 0.06807 bits respectively. This measures dilution before estimating coefficients. The fitted extension's mean classification error on this plant was 36.94% and 36.95% with half credit for ties, against 39.56% and 40.52%. Six IT and nine ZL sheets lost bits on average. Both readings cleared the planted 16/20 rule. A strong planted effect gives no assurance for a weaker one.

[Per-sheet counts, affected lines, expected gain, losses, errors, ties and decision checks](line_attachment/calibration.json) · all six simulated receipts. The expected and affected fields always describe the planted law on that design. The three gate digits indicate gain, improvement over guessing and deletion robustness in that order. The [independent readback](../tools/attach_control_audit.py) checked draws, penalty choices from saved validation losses, gradient limits, oracle arithmetic, stable losses and explicit omissions. Maximum recorded gradient below 1e−8. All 120 decisions reproduced. No penalty or test changes.

## How different are the samples?

The [structural audit](../tools/attach_addresses.py) used only the eligible ordinals and pinned E2412 layout. It checked literal and numeric locator uniqueness, side, kind, sheet, group, split, fold, source intervals and their order. Insertions and omissions leave later keys unchanged. Repeated, aliased, reversed or inconsistent addresses failed on fixtures. The two readings share 2,978 ordinary locators. ZL alone has one more. No ambiguous shared mapping was detected, so excluding or allowing all flagged matches gives identical counts below. These are address bounds only.

|Original label|Strict in both, equal / unequal slots|Selected in both, equal / unequal|Shared eligible ordinal offers on equal rows|Rows with any such offer|Same chosen ordinals on equal rows|
|---|---|---|---:|---:|---:|
|TRAIN|582 / 94|396 / 68|1,149|395|391|
|VAL|372 / 42|236 / 20|694|236|236|
|Total|954 / 136|632 / 88|1,843|631|627|

Among strict IT-only lines, ZL rejected 1,383 under its residual uncertainty rule, 23 for annotations, 12 for interruption and four for short length. ZL-only strict lines had two IT uncertainty exclusions and one absent address. For the **1,125 IT-only selected lines**, the ZL losses were 1,083 uncertainty, 19 annotations, 10 interruptions, one short and 12 strict without an offer. For **11 ZL-only selections**, IT had two uncertainty, one missing and eight strict without an offer. Uncertainty here includes any remaining failure of strict quality, beyond punctuation alone. Of the 632 jointly selected equal-width lines, one had no common offer and four had a shared option but different minimum hashes among their own offers.

The full sheet and split breakdown uses sparse counters with omitted entries zero. The 627 matching choices span 45 sheets (largest 55). They cover just 34.0% of IT selections and 85.8% of ZL. Equal ordinals cannot certify identical physical sites. No common answers were compared. [E2412](SHEET_PAIR_COVERAGE.md) and the [ordinal inventory](ADJACENT_INVENTORY.md) reconcile exactly. Of 19,502 IT links, 11,811 lack a strict counterpart and 1,083 have different line widths. Of 7,640 ZL links, ten lack the address, 22 lack a strict counterpart and 1,000 have unequal widths. Both leave 6,608 equal-width ordinal links (4,208 TRAIN and 2,400 VAL).

## Exposure and checkpoint


