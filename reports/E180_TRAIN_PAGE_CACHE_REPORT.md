# E180: Small page-memory gains with weighting and lexical-reference limits

## Registered question and permitted data

Does one fixed page-local count memory improve the already frozen M2P character baseline? The [protocol](../experiments/E180_TRAIN_page_cache_protocol_v1.md), [preregistration](../data/metadata/E180_preregistration.json) and exposure precede cache scoring. The [E179 mathematical check](E179_PREQUENTIAL_CACHE_REPORT.md) qualifies the calculation and explicitly establishes that its total cannot measure word order.

Only the six E006 main-TRAIN development prediction archives are parsed. Original transcription witnesses, strict/split/join uncertainty policies, 25-codepoint alphabet, supplied strings/lengths/boundaries and E005 five-fold physical-leaf assignments remain unchanged. Global corpus files and held-out text are not parsed; no image/CAL/FINAL source is acquired. Every original M2P and M2P_LEX baseline is reproduced within1e-10. Exposed training folds make this adaptive development, not pristine confirmation.

## Fixed conditional predictor

For each page and supplied length, q=(past_count(word)+20*q0(word))/(past_total(length)+20). q0 is the archived normalized M2P probability, fixed within view/fold. Current words are scored before observation. The literal locus prefix defines page; counts do not cross pages, witnesses or folds. Both sides retain the original physical-leaf fold/group.

The archived row order supplies a reproducible observation sequence, not a historical reading order. Saved output groups each page's rows in their original within-page order. Earlier words from an excluded development page are conditional context observations only; no global base is fitted on them. The predictor therefore answers a sequential-context question rather than independent prediction without any page observations. No alpha, decay, window, order or threshold was searched.

## Primary: equally weighted physical leaves

| View | Leaves | Pages | Tokens | M2P bits/char | Global LEX bits/char | Page cache bits/char | M2P minus cache |
|---|---|---|---|---|---|---|---|
| ZL_strict-v1 | 43 | 87 | 5682 | 1.847768 | 1.840730 | 1.837011 | +0.010758 |
| ZL_uncertain-split-v1 | 45 | 95 | 11044 | 1.854078 | 1.842250 | 1.846743 | +0.007335 |
| ZL_uncertain-join-v1 | 45 | 94 | 10237 | 1.875993 | 1.870583 | 1.872239 | +0.003754 |
| IT_strict-v1 | 45 | 96 | 14251 | 1.880083 | 1.868859 | 1.877645 | +0.002438 |
| IT_uncertain-split-v1 | 45 | 96 | 14251 | 1.880083 | 1.868859 | 1.877645 | +0.002438 |
| IT_uncertain-join-v1 | 45 | 96 | 14251 | 1.880083 | 1.868859 | 1.877645 | +0.002438 |

All-view primary improvement over M2P: **PASS**. All-view improvement over the fixed M2P_LEX reference: **FAIL**. Positive differences favor the page cache. The IT strict/split/join rows are identical, so these six rows contain four distinct analysis views, not six independent replications. A physical group can contain several manuscript pages, especially foldouts; it is not necessarily a single side.

## Secondary: weighting every admitted character equally

| View | Characters | M2P bits/char | Global LEX bits/char | Page cache bits/char | M2P minus cache |
|---|---|---|---|---|---|
| ZL_strict-v1 | 29673 | 1.704172 | 1.692830 | 1.698113 | +0.006059 |
| ZL_uncertain-split-v1 | 55277 | 1.715801 | 1.695091 | 1.716636 | -0.000835 |
| ZL_uncertain-join-v1 | 55199 | 1.735385 | 1.721297 | 1.740585 | -0.005200 |
| IT_strict-v1 | 72532 | 1.749070 | 1.728437 | 1.756066 | -0.006996 |
| IT_uncertain-split-v1 | 72532 | 1.749070 | 1.728437 | 1.756066 | -0.006996 |
| IT_uncertain-join-v1 | 72532 | 1.749070 | 1.728437 | 1.756066 | -0.006996 |

The primary improvement is small, and weighting changes its interpretation: only ZL strict improves pooled-character loss over M2P. This does not invalidate the registered primary result; both summaries answer different weighting questions and are retained. The page cache beats global LEX in primary loss only for ZL strict; pooled loss beats global LEX in none of the views.

## Fixed-score physical-leaf resampling

| View | Reference | Mean improvement | 2.5% resample quantile | 97.5% resample quantile |
|---|---|---|---|---|
| ZL_strict-v1 | M2P | +0.010758 | +0.000378 | +0.021058 |
| ZL_strict-v1 | M2P_LEX | +0.003719 | -0.009434 | +0.017088 |
| ZL_uncertain-split-v1 | M2P | +0.007335 | -0.001568 | +0.016789 |
| ZL_uncertain-split-v1 | M2P_LEX | -0.004493 | -0.017530 | +0.009053 |
| ZL_uncertain-join-v1 | M2P | +0.003754 | -0.005414 | +0.013199 |
| ZL_uncertain-join-v1 | M2P_LEX | -0.001656 | -0.013318 | +0.011239 |
| IT_strict-v1 | M2P | +0.002438 | -0.007442 | +0.013045 |
| IT_strict-v1 | M2P_LEX | -0.008786 | -0.021915 | +0.003824 |
| IT_uncertain-split-v1 | M2P | +0.002438 | -0.007442 | +0.013045 |
| IT_uncertain-split-v1 | M2P_LEX | -0.008786 | -0.021915 | +0.003824 |
| IT_uncertain-join-v1 | M2P | +0.002438 | -0.007442 | +0.013045 |
| IT_uncertain-join-v1 | M2P_LEX | -0.008786 | -0.021915 | +0.003824 |

Each contrast uses2,000 deterministic whole-physical-leaf draws of the already computed differences, without refitting. These are conditional resampling ranges, not population confidence intervals, independence guarantees or p-values. Shared base-model fits, adaptive development and related handwriting remain outside that resampling calculation.

## First-occurrence cost versus repeat benefit

| View | Page status | Global-fit status | Missing length | Tokens | Characters | M2P bits/char | Cache bits/char | Total saved bits |
|---|---|---|---|---|---|---|---|---|
| ZL_strict-v1 | first | known | no | 2832 | 13563 | 1.526172 | 1.632821 | -1446.481205 |
| ZL_strict-v1 | first | novel | no | 1496 | 9424 | 2.346255 | 2.422695 | -720.373229 |
| ZL_strict-v1 | repeat | known | no | 1327 | 6527 | 1.141976 | 0.808166 | +2178.780539 |
| ZL_strict-v1 | repeat | novel | no | 27 | 159 | 1.909694 | 0.853982 | +167.858148 |
| ZL_uncertain-split-v1 | first | known | no | 5258 | 24820 | 1.625701 | 1.783217 | -3909.525291 |
| ZL_uncertain-split-v1 | first | novel | no | 2248 | 14318 | 2.419016 | 2.533674 | -1641.667606 |
| ZL_uncertain-split-v1 | repeat | known | no | 3499 | 15912 | 1.219274 | 0.888463 | +5263.863283 |
| ZL_uncertain-split-v1 | repeat | novel | no | 39 | 227 | 2.017126 | 0.954575 | +241.199088 |
| ZL_uncertain-join-v1 | first | known | no | 4791 | 23674 | 1.596586 | 1.745157 | -3517.281596 |
| ZL_uncertain-join-v1 | first | novel | no | 2556 | 17415 | 2.352507 | 2.449403 | -1687.441531 |
| ZL_uncertain-join-v1 | first | novel | yes | 1 | 17 | 2.001481 | 2.001481 | +0.000000 |
| ZL_uncertain-join-v1 | repeat | known | no | 2850 | 13863 | 1.191503 | 0.855309 | +4660.660594 |
| ZL_uncertain-join-v1 | repeat | novel | no | 39 | 230 | 2.057347 | 0.939807 | +257.034200 |
| IT_strict-v1 | first | known | no | 6531 | 31543 | 1.667518 | 1.850816 | -5781.767526 |
| IT_strict-v1 | first | novel | no | 2898 | 18625 | 2.482054 | 2.614744 | -2471.363646 |
| IT_strict-v1 | repeat | known | no | 4773 | 22084 | 1.242222 | 0.905723 | +7431.248814 |
| IT_strict-v1 | repeat | novel | no | 49 | 280 | 2.155624 | 1.032649 | +314.432904 |
| IT_uncertain-split-v1 | first | known | no | 6531 | 31543 | 1.667518 | 1.850816 | -5781.767526 |
| IT_uncertain-split-v1 | first | novel | no | 2898 | 18625 | 2.482054 | 2.614744 | -2471.363646 |
| IT_uncertain-split-v1 | repeat | known | no | 4773 | 22084 | 1.242222 | 0.905723 | +7431.248814 |
| IT_uncertain-split-v1 | repeat | novel | no | 49 | 280 | 2.155624 | 1.032649 | +314.432904 |
| IT_uncertain-join-v1 | first | known | no | 6531 | 31543 | 1.667518 | 1.850816 | -5781.767526 |
| IT_uncertain-join-v1 | first | novel | no | 2898 | 18625 | 2.482054 | 2.614744 | -2471.363646 |
| IT_uncertain-join-v1 | repeat | known | no | 4773 | 22084 | 1.242222 | 0.905723 | +7431.248814 |
| IT_uncertain-join-v1 | repeat | novel | no | 49 | 280 | 2.155624 | 1.032649 | +314.432904 |

Global-fit known/novel status is inherited unchanged from E006. The count model dilutes the base on a new word after other words of that length have appeared; first occurrences cannot benefit. Previously seen words can benefit from the empirical page counts. These descriptive categories are determined by canonical observation order, while the total is exchangeable. They are not word meanings or independently established lexical units.

## Independent checks and interpretation

All 69,716 token predictions across564page-view records are independently reconstructed from permitted archived histories. These counts include duplicated IT views and overlapping witness/policy material, not unique independent tokens/pages. 24 fixtures pass; 1,128 midpoint/end states and 35,014 suffix predictions,24,000bootstrap draws and all aggregates are checked. Maximum token-loss difference is7.1054e-15; page count-product and reverse-order discrepancies are at most4.5475e-13<1e-10. All12403prior hashes pass. [Validation](../results/E180/v1/validation.json) and summary retain full results. Storage guards finish without events.

Observation: this fixed conditional model gives small primary gains, with reference/weighting limitations. Inference: the particular word-count memory has limited incremental predictive value relative to the existing character/lexical models in these exposed views. Hypothesis, still untested: some words might be concentrated on particular pages. This experiment does not compare observed allocation against a page-allocation null, so it cannot establish that hypothesis or attribute it to subject matter, writer, transcription or a generation mechanism. E007's original unsupported hand/Currier/illustration contrasts remain unchanged.

The same page word multiset gives the same summed cache probability under reversal or shuffling. Thus this result provides no adjacency, syntax, reading-direction, nearby-copying, language or semantic evidence. No new held-out text is exposed and no decipherment is established.

## Next step

Preserve this single-strength result rather than tuning it until it wins. A separately registered, source-free-qualified allocation control can ask whether literal words are unusually concentrated on pages while preserving supplied lengths and specified broader strata. Within-leaf and within-development-fold controls would answer different questions, neither identifying meaning or historical causation. Source fidelity and independent image reading remain unresolved in their separate lanes.

## Plain-language explanation

We gave a predictor a small memory of words already seen on the same page. We used existing training-page records and checked every prediction against a separate calculation. We did not train on reserved pages or change any spelling or word boundary.

The memory helped a little when each physical leaf had the same weight, but it usually did worse than our earlier whole-word model. When long passages received more weight because they contain more characters, most of the improvement disappeared or became a loss. Remembering repeats helps, but making room for those repeats also makes new words harder to predict.

This is a modest result about prediction, not a breakthrough in reading. The model would get the same total score if the page's words were shuffled, so it says nothing about grammar or what a word means. The next useful question is whether the manuscript puts words together on particular pages more than controlled redistributions would; that will require a separate experiment.
