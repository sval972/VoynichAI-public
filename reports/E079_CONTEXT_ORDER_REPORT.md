# E079 - Context uses information carried by actual word order

Completed2026-09-24. Prospective fixed-model control evaluation; no native text or language inference.

## Plain-language explanation

We asked whether neighboring words help the decoder choose between different words made from the same letters. The model learned word pairs from the fitting text, then read a new passage using the letter keys already selected in earlier experiments.

Context helped in all four supplied languages. Hebrew gained50 correct words out of2,000, while losing12 previously correct readings along the way. We then shuffled the words inside each small passage and ran the same decoder. That preserved every word's letters and dictionary options, but damaged the order. None of the nine shuffled versions in any language matched the improvement from the real order.

This supports a limited positive conclusion: the decoder is using some actual word-order information, rather than merely collecting dictionary matches. It still makes many mistakes and cannot recover words missing from its allowed choices. It has not established Voynich's language or translated the manuscript. Next we will consolidate these controls into a carefully qualified internal research paper and identify the remaining tests needed before native decoding.

## Fixed procedure

[Protocol](../experiments/E079_context_order_protocol_v1.md) and [registration](../data/metadata/E079_preregistration.json) precede model construction and fresh evaluation. The E064 exact-rational model formula is unchanged: half-count unigram smoothing, observed bigrams with20 times unigram backoff, exact Viterbi paths, explicit tie counting, reverse-lexicographic ties, no end-of-sequence score. E078's20,000-token fitting selection supplies word and transition counts, with resets at book/verse and500-token block boundaries.

Model states were frozen before selecting NUM/DEU positions8000:9000. Each view has2,000 new query words. Primary uses the E076 U selected key; oracle uses the true artificial key as a separate diagnostic. All candidates come from the frozen expanded dictionary. Missing bags retain an unknown position rather than deleting it.

Nine fixed random permutations shuffle whole query records within verse/block segments. Targets and candidates travel with their token IDs, so vocabulary coverage and each token's frequency prediction stay constant. These references alter adjacency and the first word after the boundary. They are descriptive destructive-order controls, not a calibrated significance test or independent source replications.

## Primary results on the new common interval

| Supplied view | Frequency correct | Context correct | Corrected errors | New errors | Net gain | Shuffled net gain min / median / max |
|---|---:|---:|---:|---:|---:|---:|
| AR_LETTERS | 1360 | 1379 | 22 | 3 | +19 | -3 / 2 / 6 |
| EN_LETTERS | 1814 | 1818 | 11 | 7 | +4 | -12 / -7 / 2 |
| HE_FINAL | 1280 | 1330 | 62 | 12 | +50 | -18 / -3 / 5 |
| LA_EXPANDED | 1505 | 1518 | 14 | 1 | +13 | -28 / -19 / -11 |

All rows have2,000 query words. Actual-order net gain exceeds all nine shuffled gains in every view. The benefit is modest in total-word terms:0.95,0.20,2.50 and0.65 percentage points for Arabic, English, Hebrew and Latin respectively. Reported gains include all regressions; they are not cherry-picked corrected examples.

The primary contextual decoder still emits93 Arabic,22 English,239 Hebrew and46 Latin wrong words, and abstains on528,160,431 and436 respectively. Candidate coverage is1,429/1,833/1,469/1,548. These ceilings remain distinct from actual recovery.

Oracle Arabic/Hebrew/Latin outputs match primary because their selected keys are exact. English oracle frequency/context scores are1,821/1,825, seven higher than primary in both cases. Context does not repair the missing candidate options caused by the primary's rare-letter mismatch.

Full summaries, block outcomes and every segment/path/permutation checkpoint are preserved. The nine references are dependent rearrangements of the same text; exceeding their observed maximum is not a claim of generalization across languages, genres or manuscripts.

## Interpretation and decision

Observation: actual-order gains exceed all fixed shuffled references under the same candidate sets and frequency baseline. Inference: local order carries useful information for this particular contextual decoder in these controls. The experiment does not test whether Voynich contains comparable word-order information, nor whether its tokenization, direction or cipher mechanism supports this model.

Do not continue tuning context parameters on these passages. The next task is [E080 evidence synthesis and publication-readiness audit](../experiments/E080_design_brief.md), separating established control capabilities from the unresolved requirements for native reading and rejection of false explanations.

## Verification and operations

[Independent validation](../results/E079/v1/validation.json):19 tests;88,000 fitting/query source IDs;160,000 count-vector candidate checks and predictions;9,400 exact full-path dynamic-program checks;80 group summaries and320 block summaries. Every permutation is independently reproduced, and frequency predictions remain invariant by token ID. All3,233 prior sealed hashes pass.

The CPU run and verification finished faster than the announced5-10minute allowance. All80 groups are checkpointed and complete. No process remains active; no GPU/Azure or native holdout use.
