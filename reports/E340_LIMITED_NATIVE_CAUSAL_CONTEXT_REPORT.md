# E340: actual previous manuscript word versus a matched pool

Independent arithmetic/source audit PASS; 4/5 registered gates PASS; primary/joint native contrast **FAIL**. The whole-word edit mixture worsens prediction relative to the ending model in both transcriptions and weightings. Its small positive advantage over the matched pool stays below the registered 0.05bit margin. This is a negative result for the fixed comparison, not a rejection of every copying mechanism or evidence for a language. [Protocol](../experiments/E340_limited_native_causal_context_protocol.md); [validation](../results/E340/v1/validation.json).

## Source and boundary support

Only E330's unchanged 1,959 selected TRAIN references enter. ZL_strict-v1 and IT_strict-v1 remain separate; physical groups f69/f80/f88/f95, original splits/development folds, full E329 documentary exclusions and LR027 manual review are retained. No excluded-word or protected-text parser is opened. Each exact reference identity includes witness, physical group, page, locus and original token index; E263 source indices are unique. Only original i/i+1 tokens within one exact locus/page/group/witness are paired. Both complete original references and their archive positions remain in pair archive. No missing-word, page, line or witness bridging.

Initial contiguous-pair counts are ZL22/275/79/134 and IT30/600/194/268 in the four registered groups. All groups meet the fixed20-pair support gate. Transcription adjacency is not independently verified physical or temporal writing order, especially in circular labels. No image or chronology inference is made.

Eight leave-one-physical-group-out fits use all original pairs from the other groups. RAW, ENDING, EDIT, LOCAL and POOL share those fitting/evaluation populations, literal ASCII26 and proper word stopping. Actionalpha1/2, emissionalpha1/10, endingstrength20 and editweight1/4 are unchanged. The actual held previous word only conditions its prediction, never parameter or pool fitting. Pool parents are exactly fitting previous-word occurrences matched for length/ending and weighted by original frequency; the actual parent is included when present. Unsupported strata give both LOCAL and POOL the identical ENDING fallback.

## Observations

Bits are descriptive per complete target token; positive gain means LOCAL predicts better. Exact probability fractions are retained; these rounded values do not change any threshold.

| Witness/weighting | Pairs | RAW | ENDING | EDIT | LOCAL | POOL | LOCAL over ENDING | LOCAL over POOL |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL_strict-v1 token_weighted | 510 | 12.093546 | 12.126285 | 22.389067 | 12.385888 | 12.406310 | -0.259603 | 0.020422 |
| ZL_strict-v1 equal_group | 510 | 12.128283 | 12.208143 | 22.064761 | 12.463036 | 12.497496 | -0.254893 | 0.034460 |
| IT_strict-v1 token_weighted | 1092 | 11.340086 | 11.241911 | 21.734858 | 11.540731 | 11.546861 | -0.298819 | 0.006131 |
| IT_strict-v1 equal_group | 1092 | 11.757850 | 11.730744 | 21.961225 | 12.026793 | 12.035799 | -0.296049 | 0.009006 |

| Witness/group | Fit pairs | Evaluation pairs | Matched pairs | LOCAL over ENDING | LOCAL over POOL |
|---|---:|---:|---:|---:|---:|
| ZL_strict-v1 f69 | 488 | 22 | 21 | -0.309253 | 0.006852 |
| ZL_strict-v1 f80 | 235 | 275 | 264 | -0.268319 | -0.002523 |
| ZL_strict-v1 f88 | 431 | 79 | 70 | -0.134940 | 0.126039 |
| ZL_strict-v1 f95 | 376 | 134 | 127 | -0.307060 | 0.007472 |
| IT_strict-v1 f69 | 1062 | 30 | 30 | -0.331672 | -0.007416 |
| IT_strict-v1 f80 | 492 | 600 | 586 | -0.314444 | -0.005189 |
| IT_strict-v1 f88 | 898 | 194 | 181 | -0.223135 | 0.040570 |
| IT_strict-v1 f95 | 824 | 268 | 260 | -0.314947 | 0.008059 |

All four groups remain in both weighting summaries. Matched support is482/510ZL and1,057/1,092IT;28/35target rows use common fallback. Known/novel supported parents are206/276ZL and601/456IT. Each witness has20matched pairs in all4groups, so post-fit support passes. All group contrasts, including small positive values, are retained. Empty-group loss would be typed unavailable rather than zero; none occurs here. E330 used a broader whole-token population and different comparison, so its old losses are not matched baselines for these paired targets.

Registered gates:

- original_identity_and_prefit20pairs_in3groups_both_witnesses: **PASS**.
- all_original_references_fit_counts_exact_probabilities_10_fixtures: **PASS**.
- postfit20matched_pairs_in3groups_both_witnesses: **PASS**.
- LOCAL_gain_over_ENDING_and_POOL_gt005_both_weightings_witnesses: **FAIL**.
- operational_producer900_independent1800_peak1GiB: **PASS**.

No gain lies within the fixed1e-8ambiguity band of the0.05margin. Failure therefore does not reflect uncertain rounding. Standalone EDIT has substantially worse loss than the matched ending model; a fixed quarter-weight edit component also hurts. A small positive LOCAL-over-POOL gap does not outweigh that cost or meet the primary conjunction. No weight, smoothing, order, representation, corpus quota or historical-context adjustment rescues these scores.

## Independent audit and inference

Ten boundary fixtures pass, covering consecutive references, omitted-word gaps, locus/page/witness/group separation, duplicate identities/source indices, invalid indices, input/order retention and closed roles/spelling. The auditor independently sorts token indices inside exact locus blocks and rebuilds the same1,602pairs. It rebuilds minimum-edit alignments/tie counts, action/emission/ending/EOS counts and frequency pools, then uses separately qualified backwards path sums without producer pair/probability/helper imports. All8,010five-model complete-word densities and preserved reference/support fields agree exactly; bit summaries agree within1e-8.

Producer49.296s/peak46.97MiB; independent math47.616s/total91.959s. 37,438prior hashes intact. Both guards closed without physical storage events. CPUonly; no GPU, Azure, new download, researcher contact, publication or reset.

This is small reused TRAIN-development cross-validation, not new manuscript generalization or semantic confirmation. Minimum-edit fitting is heuristic, not a qualified latent-likelihood estimator; a poor fit can hide a real dependency. Conversely, grammar, morphology, topic, repetition and finite-pool fitting can yield actual-parent gains without a nonsemantic copying process. Content and proposed handwriting groups remain confounded. Negative results constrain this fixed estimator/comparison, not every possible process or whether the manuscript has meanings. No language, sounds, literal key, physical glyph equivalence or decipherment percentage is inferred. Original E327 power and E329 five-fold failures remain unchanged.

## Research decision

Close this fixed native neighboring-word comparison and its parameter grid. Preserve all source and control results. Next prioritize independent historical/physical/semantic constraints on proposed readings, including primary correspondence and explicit separation of firsthand observations from later attribution. If a later likelihood estimator is justified, its conditional stopped law and regularized objective need separate source-free qualification and fresh registered controls; it cannot retroactively repair E340.

## Plain-language explanation

**Question.** Does knowing the exact previous manuscript word help us predict the next word beyond simpler information about its size and ending?

**Approach.** Keep consecutive original tokens from the already selected training pages. Learn on other physical groups. Compare an ending-based model with one that partly copies and edits the exact previous word, and with a pool of similar-sized words with the same ending.

**Findings.** The exact previous word is slightly more useful than the pool, but adding the edit process makes predictions worse than the simpler ending model. The fixed experiment fails its improvement criterion in both transcriptions.

**Limitations.** This does not prove there is no copying. Our fitting method may miss a real process, and ordinary meaningful language can also have neighboring-word patterns. It does not translate any word.

**Next step.** Keep this failure, stop tuning this comparison, and seek independent historical or physical evidence that can constrain a proposed reading.
