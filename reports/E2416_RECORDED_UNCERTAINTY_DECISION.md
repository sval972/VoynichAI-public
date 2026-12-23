_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2416 | Word contacts did not help predict recorded spacing uncertainty

21 December 2026 · Exploratory development · **Closed. Park this predictor.** The added information slightly worsened average predictions on 43 held-out sheets. All four decision checks failed. We still have substantial losses when we require both transcriptions to be clear, and no evidence here that those losses are random.

## What we asked

Given two comparable lines in the IT transcription, which one carries at least one doubtful division in ZL? Both lines came from the same face and had the same record kind and IT word count. We gave the model no proposed ZL positions. This differs from the supplied candidate spaces used in E2129 and E2141. The [registered comparison and prior work](../experiments/E2416_RECORDED_UNCERTAINTY.md) and [editorial documentation](E2416/recording.md) explain why this is a question about two recordings. There were zero explicit marks among 2,978 ordinary IT records and 1,273 marked rows among 2,979 ZL records. That asymmetry prevents a reverse test. An unmarked row can contain other damage.

The baseline used IT position, lengths, sign counts and separate counts of the signs ending and starting words at divisions. We then added the frequency with which particular signs actually met, after removing the expected frequency from the separate counts. A third model instead paired each ending with the start at the next division, wrapping around the row. That displacement preserves both sets of counts. We predicted which line in source order had the mark using paired logistic regression. All five outer folds kept physical sheets together. Scale estimates and penalty selection used fitting sheets alone.

## Held-sheet results

Lower loss is better. Loss is in bits per comparison, averaging pairs within sheets and then sheets equally. Equal odds would cost one bit. Accuracy credits ties by half. Parentheses give 95% ranges from 2,000 whole-sheet bootstrap draws at fixed fits.

|Model|Loss|Accuracy|
|---|---:|---:|
|Baseline|1.000946 (0.978831–1.025507)|51.31% (43.76–58.78%)|
|Actual contacts|1.001029 (0.978774–1.025573)|51.40% (43.84–58.83%)|
|Displaced contacts|1.000836 (0.978736–1.025361)|51.21% (43.63–58.71%)|

|Contact gain in bits|Required|Observed|Bootstrap range|Range after one sheet omission|
|---|---:|---:|---:|---:|
|Over baseline|≥0.01|−0.000083|−0.000549 to +0.000397|−0.000179 to +0.000030|
|Over displacement|>0|−0.000193|−0.001176 to +0.000550|−0.000355 to +0.000147|

Each gain also had to stay positive under **every** omission. Only removing q10-1 made either gain positive. The [sheet appendix](E2416/sheets.md) gives every omission and the selection counts. The tiny accuracy increase did not satisfy the preselected loss criterion.

|Original label|Pairs / sheets|Baseline loss / accuracy|Contact loss / accuracy|Displaced loss / accuracy|Gain over baseline / displaced|
|---|---:|---:|---:|---:|---:|
|TRAIN|1,974 / 33|1.003276 / 50.75%|1.003105 / 50.83%|1.003165 / 50.72%|+0.000171 / +0.000060|

Both labels refer to exposed development material and can occur on the same sheet. Many pairs reuse rows. Fitting folds overlap and the resampling and omissions hold the fits fixed. These descriptive ranges omit training variability. No significance or exclusion follows.

## Which windows were lost?

The metadata check found one matching ZL record for every strict ordinary IT line. Structural exclusions took priority over any other flags.

|ZL counterpart|IT lines|Adjacent IT windows|
|---|---:|---:|
|Absent|0|0|
|Structural exclusion|39|285|
|Admitted, explicit doubtful division|1,077|9,228|
|Admitted, other damage only|306|2,298|
|Strict|1,090|7,691|
|Total|2,512|19,502|

The first four rows account for all **11,811** windows with no strict ZL window on that line. Of the other 7,691, unequal word counts affected 1,083, leaving 6,608 equal-rank matches in the [earlier inventory](ADJACENT_INVENTORY.md). No earlier comparison was rerun.

The 39 excluded rows break down into 23 annotation, 12 interruption and four short records. Separately, **overlapping** flags include explicit uncertain spacing on 1,090 rows (9,338 windows), of which 13 rows (110 windows) were structurally excluded. Alternative readings affect 354 rows (2,854 windows), ligatures 189 (1,534), illegibility 86 (774) and rare codes 57 (468). These totals cannot be added. A short strict token sequence can result from the transcription filters.

Losses by section were B 1,931/3,387, H 2,356/4,032, P 582/892, S 5,840/9,379, T 319/488 and unknown 783/1,324. Five sheets in quire 20 accounted for 4,848 losses (41.0%), led by q20-6 with 1,202. That sheet alone contributed 488 of the 3,035 pairs.

The 2,473 admitted lines yielded 334 matched sets containing both labels. Together they covered 1,790 distinct rows (847 marked) on 106 faces, or 14,768/19,502 strict IT windows (75.7%). At most 663 comparisons can avoid reusing a line. The five folds supplied 576, 724, 444, 1,122 and 169 pairs respectively.

## What the controls establish

Each law supplied 20 independently seeded artificial datasets with 40 sheets each. The [control audit](E2416/calibration.json) reports 95% Wilson ranges over seeds and mean gains in bits.

|Generator|Full calls|Range|Over baseline|Over displacement|
|---|---:|---:|---:|---:|
|Strong planted contact effect with fixed margins|20/20|83.9–100%|+0.346252|+0.329510|
|Measured length nuisance alone|0/20|0–16.1%|−0.000226|−0.000217|
|Unobserved common cause|20/20|83.9–100%|+0.324072|+0.264249|

The first two met the ≥16 and ≤1 gates. In the third, a hidden row property changed both the contact pattern and marking probability. Contacts played no causal role once that property and length were given. Even a strong prediction could therefore reflect shared recording conditions. The controls give no guarantee of sensitivity to weak effects.

## Exposure, verification and decision


The freeze preceded controls and fitting. [Invented tests](../tools/check_recorded_fit.py) checked reversal, displacement, fitting isolation, zero columns and optimization. The [independent audit](../tools/recorded_audit.py) rebuilt pair membership and labels from the pinned layouts and recalculated losses, accuracy, splits, omissions, bootstrap ranges and decisions from saved predictions. It checked the recorded penalty choices and all 60 controls. [Audit receipt](E2416/audit.json). To verify the completed record locally, run `python -I -B tools/recorded_audit.py development`. It does not refit.

