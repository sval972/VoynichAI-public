_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2413 | Earlier vocabulary helped a little, but the comparison failed its checks

21 December 2026 · Exploratory development · **Close once without promotion.** IT gained about half the required 0.01 bits per eligible word. ZL just cleared it. The same procedure also passed too often on invented pages whose topics had been shuffled away. This leaves the reason for the gains unresolved. No matched-page nomination, substitute threshold, exclusion, rating change or claim about meaning.

## What the predictor could see

[Registration](../experiments/E2413_REMOTE_WORDS.md) · [deterministic rules and controls](../experiments/E2413_MODEL.md) · [complete tables and omissions](remote_word/development.md)

Imagine that an early word can point to a set of other words likely to appear later. Each distinct word separated from the current line by at least one intervening ordinary record selected sides on *other fitting sheets*. We counted their words after setting aside that anchor and every spelling within one edit of it. Each nonempty side had the same vote, then each anchor had the same vote. With no qualifying donor we used the fitting unigram. A different anchor can still supply a repeat. All eligible targets stayed in the test, including repeats.

The baseline already used spelling, layout, hand, section, preceding edges, page and recent reuse, plus sides selected by anchor length and first and last signs. The additional component selected by exact spelling. A third version reassigned anchor identities inside the same edge and frequency classes. Inner held folds learned the mixture weights separately. Each outer fold held out entire physical sheets. Every forecast used only the visible prefix of the evaluation side, known metadata and fitting information. No candidate list, target length, other transcription or future text. This question differs from [E2412](E2412_SHEET_FORECAST_DECISION.md), which concerned the immediate predecessor on a larger roster.

## Development findings

Higher numbers mean better probability forecasts. These are means within sheets, then equally across the 45 contributing sheets in each view. A positive fixed-fit range is not evidence of a calibrated test. The two views share manuscript material, including 5,500 locations with matching ordinals and recorded widths.

|Reading|Events|Gain, bits|95% fixed-fit sheet range|Gain over reassignment|Gain after any sheet omission|Gain on new, non-near words|
|---|---:|---:|---:|---:|---:|---:|
|IT|17,427|0.005343|0.002862 to 0.008239|0.003637|0.004490 to 0.005657|0.006761|
|ZL|6,344|0.010080|0.004772 to 0.015619|0.007134|0.008566 to 0.010808|0.005886|

The geometric mean assigned probability increased about 0.37% and 0.70%. Gains were positive on 36 and 33 sheets respectively. All omissions retained the sign, the predeclared requirement for omissions. Weighting tokens directly would give 0.003556 and 0.004677. Original TRAIN/VAL gains were 0.003220/0.006643 IT and 0.005669/0.013180 ZL. VAL had shorter records and more concentrated support. [The labels overlap in sheets](E2413_CONTEXT_AND_SPLITS.md) and carry no new blind credit.

**Which words contributed?** After seeing the summaries, split the registered first-appearance category by subtracting the non-near subset using [existing sums alone](../tools/remote_decomposition.py). Divide each part by *all* eligible events on its sheet, then average the contributions. They add to the primary mean up to rounding. The conditional non-near means in the table above instead divide by non-near opportunities only.

|Reading|Exact earlier return|First appearance within one edit|First appearance farther away|
|---|---:|---:|---:|
|IT|6,634 / −0.000466|6,196 / +0.002582|4,597 / +0.003227|
|ZL|1,810 / −0.000159|2,167 / +0.006460|2,367 / +0.003779|

Exact returns detracted slightly. In ZL most of the gain came from first appearances resembling previous spellings. Reuse with small changes is a credible rival. In IT more came from words farther away. Edit distance does not identify common roots. Even distant gains may reflect templates, spelling conventions, smoothing or the mixture reweighting the other components.

The disruption changed side weights for at least one anchor at 17,366 IT and 6,248 ZL events. The corresponding component value at the answer changed numerically at 14,481 and 4,653. Only 733,800 of 2,085,645 IT and 101,976 of 354,075 ZL event-anchor references changed side weights. Many selectors were untouched. These counts overlap on the same page. A single reassignment cannot characterize variation across possible disruptions.

## Calibration is decisive

[All 66 control receipts and ranges](remote_word/controls.md) · [sources](../experiments/E2412_EXTERNAL.md) · [cookbook](../literature/notes/E2412_COOKBOOKS_20261221.md)

|Control, ten paired draws|IT passes|ZL passes|Both pass|Joint 95% Wilson range|
|---|---:|---:|---:|---:|
|Persistent topic|10|10|10|72.2–100%|
|Shuffled topic|2|4|2|5.7–51.0%|
|Local copying|1|3|1|1.8–40.4%|

The large planted effects (0.705–0.802 bits IT, 1.255–1.530 ZL) showed that the procedure can detect these artificial associations. Both nulls preserved the fold-specific token bags. The shuffled null exceeded the one-in-ten limit in **both** readings and jointly. The copy null exceeded it in ZL. Shuffled gains reached 0.0132 and 0.0218 respectively. Preserving the finite bag can retain fold composition, and two fitted mixtures can differ in smoothing even without recurring topics. This small exercise neither estimates the true false-positive rate precisely nor demonstrates sensitivity around 0.01. The point-count failure was enough to prevent promotion.

The three separately reflowed practice works yielded IT-layout/ZL-layout gains of 0.004311/0.002585 for Latin, 0.015453/0.000592 for Gothic and 0.002636/0.002983 for Farmer. Only Gothic on the IT layout passed individually. The reflow intentionally preserves the assessment geometry instead of the original document structure. These exposed materials cannot support a claim that natural writing would pass.

## Audit and stop


