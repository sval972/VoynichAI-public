# E146: Frozen ordering control fails

2026-10-02. [Protocol](../experiments/E146_feature_order_protocol_v1.md), row orders, all outputs, metrics, [summary](../results/E146/v1/summary.json), [verification](../results/E146/v1/validation.json).

## Findings

The frozen paired model has 329 original development errors out of 359 targets. Reversing feature rows gives 332; rotating gives 334; replacing rows by their per-column mean gives 359. Twenty deterministic permutations give error counts 326-330, with median 328. Original order is strictly better in only two draws, tied in six and worse in twelve. The primary prediction that original order beats reversal, mean and median permutation fails.

Reversal, rotation and permutation preserve time length, bias and the exact multiset of contextual feature rows. Mean replacement preserves the average but removes variation. These are counterfactuals of the fixed feature sequence, not plausible manuscript reconstructions or evidence about historical writing direction. Both fixed arms and all 42 eligible rows were evaluated; every output and failed comparison remains available.

The result constrains this small model: E145's four-error pairing advantage does not establish reliable ordered character recognition. Lower edit count under scrambling can arise from changes in greedy repetition collapse and output length. That mechanism is a hypothesis to audit next, not a certified explanation here. No p-value, general OCR accuracy or population failure claim is made; all views descend from one exposed page and two fixed models.

## Verification and next step

Thirty-one fixtures pass. Independent reconstruction verifies 1,008 feature controls, 2,016 decoded outputs, 96 metric aggregates and 9,423 prior hashes. Original-control metrics reproduce E145. No refit, resize, source correction, new native data, GPU or Azure use occurred; final26native test remains closed. Same training-budget/model-setting rescue is not being pursued on these columns.

Next audit frozen emission paths, decoded length and optimal edit-operation ambiguity to test why permutation can reduce error without reading the line. [Next design](../experiments/E147_design_brief.md).

## Plain-language explanation

A reader should usually benefit from letters appearing in their proper order. Our small model does slightly worse, on average, when given the original feature order than when those features are shuffled. It therefore has not passed a useful reading test, despite the earlier small win over wrong labels.

The shuffled sequences are artificial software controls, not altered manuscript evidence. We kept the model and answers fixed, so we can examine its behavior without tuning it into a success.

Next we will check whether the model outputs too few characters and whether shuffling changes how repeated guesses collapse. That could explain a lower error score without any improvement in understanding the text.
