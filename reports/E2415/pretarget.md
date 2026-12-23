# E2415 | What can be checked before measuring any color?

[Registration](../../experiments/E2415_BLUE.md) · [Scope amendment](../../experiments/BLUE_HEADER_AMENDMENT_20261221.md) · [Prior stop](../BLUE_AREA_FEASIBILITY.md). This is a record of controls and exposure, with no manuscript image outcome.

## Held-out vocabulary

The isolated projection checked all prior line masks and side totals in both readings for 56 qualified sides, 688 P0 rows per view. No images loaded. For each test side count a match anywhere in training, first excluding its sheet, then excluding its gathering. Shape is initial, final and width capped at eight. Counts. Shares here weight individual tokens. The primary comparison weights sheets.

| View and key | Eligible | Known off sheet | Unknown off sheet | Known outside gathering | Unknown outside gathering | Only within gathering on another sheet |
|---|---:|---:|---:|---:|---:|---:|
| IT word |3577|2472|1105|2455|1122|17|
| IT shape |3577|3397|180|3381|196|16|
| ZL word |2978|2028|950|2003|975|25|
| ZL shape |2978|2826|152|2807|171|19|

Exact token coverage is 69.1% and 68.1% off sheet. Shape reaches 95.0% and 94.9%. No side has an empty known vocabulary or shape vector under either holdout. Summing distinct unknown words **within each side**, IT has 1,086 off sheet and 1,102 off gathering, ZL 939 and 963. These sums can include the same word more than once. A shape may be known outside a gathering even when a specific word is local. The low local-only token count does not bound frequency dependence or the size of a signed difference after normalization. No rule changed.

## Orientation and acquisition

Residual means in delivered rows are observed height minus the height implied by the requested rectangle at width 360. Each face counts once. The [audit](../../tools/blue_residual.py) prints every split × gathering × face cell, including signed sums and separate tails. The first row includes an additional singleton verso. Other rows concern paired files only.

| Population | Leaves or faces | Recto mean | Verso mean | Recto failures | Verso failures |
|---|---:|---:|---:|---:|---:|
| Entire ledger |79 faces|−.183|−.676|3|12|
| Paired |28|−.232|−.695|2|9|
| TRAIN |15|−.202|−.714|1|5|
| VAL |13|−.267|−.672|1|4|
| q1 |2|+.422|−1.106|1|1|
| q2 |3|+.350|−1.556|0|3|
| q3 |8|−.411|−.712|0|2|
| q4 |4|−.649|−.288|0|0|
| q5 |3|+.079|−.180|0|0|
| q6 |4|−.004|−.378|0|1|
| q7 |4|−.686|−.917|1|2|

Both splits show the same overall direction, but q4 reverses it. Neither provenance nor an association with color can be inferred from this imbalance alone.

**A limited worst case.** Suppose two raster masks have identical width, share every pixel of the shorter, and differ only by adding d complete rows to reach height H. Write p for the passing share in the common part and q for that in the added rows. The new share minus the old is d(q−p)/H, so its absolute value is bounded sharply by d/H. Dropping those rows reverses the sign. Taking square roots increases the maximum difference to √(d/H), attained by p = 0, q = 1. The paired contrast change is at most the sum of the two face bounds, with opposite errors possible. Exhaustive two-pixel-wide masks through five common and three added rows pass both inequalities.

For H = 550 and width 360, placing 36 qualifying pixels in every row gives no change for one, two or three extra rows. Adding three blank rows to that 10% field lowers the fraction by .0005455. Concentrating all blue in one, two or three complete edge rows on blank paper instead changes the share by .001818, .003636 or .005455 and the square-root outcome by .04264, .06030 or .07385. A fractional aspect discrepancy need not arise by adding or deleting rows. With different sampling, threshold crossings can occur anywhere in the field. These numbers cannot bound the actual derivative error, even for a zero height residual.

## Integrity checks

[Receipt replay](../../tools/blue_receipt_check.py) authenticated all 160 original gzip blobs against local commit 661b92c24a, checked each case and view, and reproduced the aggregate errors, omissions, sign and tie diagnostics and decisions from saved predictions without fitting. The original joint counts were 40 planted and zero for each rival. Those cases remain spent. The previous calibration concerns two frequent markers and a large effect. Its uncertainty and original limitations remain unchanged.

## A workshop effect can pass

[Stress assumptions](../../experiments/E2415_STRESS.md) and [implementation](../../tools/blue_stress.py) frozen at 246a6f48ab. All 200 paired cases retained, each on the same recorded geometry with new invented spellings and targets. Each view must improve by at least 10%, keep a positive gain when every sheet is omitted in turn and keep a positive gain holding out gatherings. The intervals are Wilson 95% for simulated joint calls under that particular generator. The views share latent states. They cannot count as two replications.

| Mechanism | IT /40 | ZL /40 | Joint /40 | Joint interval |
|---|---:|---:|---:|---:|
| Workshop routine shared by writing and paint |37|34|34|70.9–92.9%|
| Acquisition asymmetry with unrelated words |0|0|0|0–8.8%|
| Spelling and acquisition coupled by batch |33|20|16|26.4–55.4%|
| Same-shape markers in 3% of positions |32|17|13|20.1–48.0%|
| Same-shape markers in 1% of positions |3|0|0|0–8.8%|

**The strongest objection to a semantic reading is constructive.** Suppose the workshop alternates between two spelling habits. The same routine affects how much color gets applied. Learning those habits can predict color even on an unseen gathering. Knowing only a hand and gathering label misses the face-specific part of the routine. This is a genuine predictive association by construction. Neither lexical meaning nor causal influence from text is needed. The original additive style rival did not exercise this mechanism.

The coupled scenario deliberately used the sign of a header deviation to stand for an unobserved batch associated with writing practice. No native evidence establishes this coupling, or that real color error follows the chosen magnitude. With unrelated spellings the same acquisition pattern alone yielded no joint call. This does not clear acquisition as a general rival. No header deviations enter the actual model. No leakage from evaluation labels into training was identified. These examples defeat a content-specific interpretation, while leaving the narrower predictive comparison intact for review.

The rare cases retain a strong latent difference but express it in fewer words. Joint detection fell to zero at 1%. A failure cannot exclude sparse links. No threshold or cohort was changed. The linear-system audit checked every prediction of the first case of each mechanism and reading. The saved arithmetic passed all 200 cases. Each batch took 26–28 seconds locally. Reproduce from saved predictions with `python -I -B tools/blue_stress.py summary`. No batch restart needed.
