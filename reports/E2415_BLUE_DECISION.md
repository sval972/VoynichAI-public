_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2415 | Vocabulary gains were small and depended on one sheet

21 December 2026 · Exploratory development · **Closed. Neither reading passed.** Adding whole words to a prediction based on layout, metadata and spelling shape reduced squared error by **4.11% in IT** and **5.41% in ZL** on unseen sheets. The [registered screen](../experiments/E2415_BLUE.md) required at least 10% in both, a positive change after every sheet deletion and a positive change when entire gatherings were held out. Omitting one physical sheet erased both gains. No nomination, exclusion, alternative color, significance claim or rating change.

## What was predicted

For each of 28 leaves, predict the difference between its two recorded sides in the square root of the fraction of pixels meeting the blue rule, recto minus verso. Each original central JPEG contributes its entire decoded RGB array. Hue is at least 190° and below 260°, saturation at least .25 and value at least .20. Any object or artifact can contribute. Two independent formulas agreed on all 56 counts using the same decoder. This measures the delivered files. Neither the scene's physical area nor flower identity is known.


|Held out|Reading|Baseline error|With vocabulary|Reduction|Direction correct, base → full|Ties, base → full|
|---|---|---:|---:|---:|---:|---:|
|One sheet|IT|.00392353|.00376243|4.106%|7 → 6|5 → 5|
|One sheet|ZL|.00395865|.00374448|5.410%|7 → 7|5 → 5|
|One gathering|IT|.00361175|.00351984|2.545%|8 → 7|5 → 5|
|One gathering|ZL|.00365411|.00352966|3.406%|7 → 8|5 → 5|

All four rows cover 28 leaves, 19 sheets and seven gatherings. The five tied leaves had equal outcomes. Predictions within 10⁻¹² of zero also count as ties. Thus only 23 leaves supplied a direction in each row. A lower squared error need not mean more correct directions.

For each reading the single lowest gain and single largest absolute change in gain occurred when **q7-1** was deleted and all remaining sheet fits recomputed. IT dropped **5.039 percentage points to −0.933%**, ZL **6.893 points to −1.483%**. The other 18 deletions stayed positive in each. There were no tied extrema and no zero baseline errors. The finding describes sensitivity to one omission. It does not establish what caused it.

## Measurement and disclosure

* 27 of 56 sides had zero qualifying pixels. Shares ranged from zero to 1.96763%, with mean .13934%, median .000489% and population standard deviation .36953 percentage points. The sole maximum overall and for versos was f16v. The sole recto maximum was f56r at 1.90227%. The largest face supplied 25.22% of the sum of face fractions.
* Ten leaves had more on the recto, 13 on the verso and five tied. Signed root differences ranged from −.140272 to +.137923, with mean −.003477, median zero and population standard deviation .050508. Leaf 16 contributed 14.29% of the sum of absolute differences.
* Complete machine-readable appendix gives every face count, denominator, fraction, maximum, spread and flag, all 28 contrasts, main and gathering predictions and every refitted deletion for both readings. Each block contains the leaf and sheet counts, signed errors (prediction minus observation), squared errors, losses, direction tallies and deletion leverage. Two-element arrays are baseline then full. The eleven former height failures and eight affected sheets are marked for disclosure only. No flag affected fitting, eligibility, weights, deletions or decisions. Extrema and gates · [mechanical derivation](../tools/e2415_readback.py).
* [Original height stop](BLUE_AREA_FEASIBILITY.md) and [amendment](../experiments/BLUE_HEADER_AMENDMENT_20261221.md) remain in force as history. After counting headers and before registration and association, the revised scope fixed the archived derivatives exactly. All 56 files stayed in. Nine of the eleven flagged faces were versos. This imbalance could track acquisition and sheet. The [roughly 0.4 percentage-point bound](E2415/derivatives_and_amount.md) assumes inserting or removing a strip with all shared pixels unchanged. It cannot bound unknown resampling or diagnose a server process. Prior visual exposure in November rules out blind discovery credit.

## Why this stops here


## One completed attempt



Terminal record · alignment · runtime · verification outputs. Read-only verification from the project root uses `python -I -B tools/e2415v2/tables_check.py`, `python -I -B -S tools/e2415_output_check.py completed` and `python -I -B -S tools/e2415_readback.py`. No launch command is available for reuse.
