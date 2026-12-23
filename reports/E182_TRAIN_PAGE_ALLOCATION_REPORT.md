# E182 — TRAIN words are concentrated by page under two fixed allocation controls

2026-10-03. All registered primary/secondary predictions pass. This is structural evidence under named conditional controls, not a translation, language identity or production mechanism.

## Fixed question and observations

E180 gave small page-memory prediction gains under equal-leaf weighting, with weak pooled/global-lexical comparisons. E182 asks a different question: does the original assignment of literal words to pages have lower complete count-cache loss than conditional redistributions? Keep alpha20, the archived fold-specific M2P baseline, destination page/leaf/fold and every supplied-length slot unchanged. Every word occurrence is used once. Within-leaf redistributions test differences between pages on the same physical leaf; broader fold redistributions also mix vocabularies across leaves. They do not provide the same attribution.

Each scope/view uses exactly199seeded occurrence permutations. A smaller total cache loss is more concentrated under this fixed predictor. The reported tail is (1+null losses no larger than observed+1e-12)/200. Zero such draws gives.005, the resolution floor; it is not an exact probability of the null and does not prove a language. No combined familywise or independent six-replication claim: the six witness/spacing views have four distinct fingerprints, and the three IT views share data and random streams.

| View | Scope | Null draws | Draws in tail | Conditional tail | Mean null minus observed bits | Difference bits/character | Movable slots | Leaves with movable slots | Single-page leaves |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL_strict-v1 | physical_group | 199 | 0 | 0.00500000 | 299.79588540 | 0.01010332 | 5071 | 35 | 8 |
| ZL_uncertain-split-v1 | physical_group | 199 | 0 | 0.00500000 | 486.75362272 | 0.00880572 | 10177 | 39 | 6 |
| ZL_uncertain-join-v1 | physical_group | 199 | 0 | 0.00500000 | 494.74565999 | 0.00896295 | 9340 | 39 | 6 |
| IT_strict-v1 | physical_group | 199 | 0 | 0.00500000 | 693.67188161 | 0.00956367 | 13207 | 40 | 5 |
| IT_uncertain-split-v1 | physical_group | 199 | 0 | 0.00500000 | 693.67188161 | 0.00956367 | 13207 | 40 | 5 |
| IT_uncertain-join-v1 | physical_group | 199 | 0 | 0.00500000 | 693.67188161 | 0.00956367 | 13207 | 40 | 5 |
| ZL_strict-v1 | development_fold | 199 | 0 | 0.00500000 | 1290.29941932 | 0.04348396 | 5677 | 43 | 8 |
| ZL_uncertain-split-v1 | development_fold | 199 | 0 | 0.00500000 | 2984.05992090 | 0.05398375 | 11038 | 45 | 6 |
| ZL_uncertain-join-v1 | development_fold | 199 | 0 | 0.00500000 | 2704.68680726 | 0.04899884 | 10230 | 45 | 6 |
| IT_strict-v1 | development_fold | 199 | 0 | 0.00500000 | 4461.17960056 | 0.06150636 | 14247 | 45 | 5 |
| IT_uncertain-split-v1 | development_fold | 199 | 0 | 0.00500000 | 4461.17960056 | 0.06150636 | 14247 | 45 | 5 |
| IT_uncertain-join-v1 | development_fold | 199 | 0 | 0.00500000 | 4461.17960056 | 0.06150636 | 14247 | 45 | 5 |

Both all-view registered predictions pass at<=.05. Observed loss beats every registered draw under both scopes. This establishes unusual page allocation relative to those particular exchangeable nulls, including a within-leaf contrast. A difference between leaves alone cannot explain that restricted contrast, but page-level scribal/layout/genre/production/transcription differences remain possible. Global alternative mechanisms have not been ruled out.

| View | Token slots | Characters | Pages | Physical leaves |
|---|---:|---:|---:|---:|
| ZL_strict-v1 | 5682 | 29673 | 87 | 43 |
| ZL_uncertain-split-v1 | 11044 | 55277 | 95 | 45 |
| ZL_uncertain-join-v1 | 10237 | 55199 | 94 | 45 |
| IT_strict-v1 | 14251 | 72532 | 96 | 45 |
| IT_uncertain-split-v1 | 14251 | 72532 | 96 | 45 |
| IT_uncertain-join-v1 | 14251 | 72532 | 96 | 45 |

Every original slot and immobile stratum remains in the score. A stratum is movable only when it spans at least two pages and two literal types. Single-page leaves cannot provide within-leaf page comparisons; these support limits remain in the complete results. Counts across views are overlapping/duplicated observations, not unique independent tokens or pages.

## Verification and interpretation

43scientific fixtures pass. The independent verifier reconstructs all2,388seeded donor vectors, supplied-length/fold/leaf constraints, observed E180page/leaf scores, complete page/leaf null scores, fixed-base invariance, support counts, tails and every predicate. Complete baseline M2P loss is invariant under all redistributions; per-leaf baseline invariance is checked within-leaf. Complete cache NLL avoids a broad redistribution's change in equally weighted leaf baseline difficulty. E180original weights and negative globalLEXcomparisons remain unchanged.

The cache total depends on page word counts and is invariant to within-page word order. This finding therefore does not identify adjacency, grammar, direction, nearby copying or word meanings. It can coexist with E180weak predictive improvements: concentration relative to redistribution and improvement over a strong fitted baseline are different questions. E007's original unsupported hand/Currier/illustration gates stay unchanged; this is a separate fixed question with its own controls.

Only existing sealed TRAIN archive rows were read. No global corpus parse, new sources, CAL/FINAL/native validation/test/unselected/author-test exposure, fitting or cache-strength search. All complete permutation ledgers and negative prior results remain. LR004documents distribution/shuffle prior art; no algorithmic novelty claim.

## Plain-language explanation

**Question.** Are particular words grouped on particular pages more than we would expect after controlled rearrangement?

**Approach.** We kept the pages' word lengths and earlier prediction model fixed. We rearranged words199times in two ways: between pages on the same leaf, and across more leaves. We checked every rearrangement with a separate calculation.

**Findings.** The original page arrangement looks more concentrated than every rearrangement we tried, even when words stay on the same leaf. That is useful evidence that page-level word choice matters in these training records.

**Limits.** We still do not know what the words mean. Different subjects are one possible explanation; differences in writing, layout, transcription or a text-generating process could also matter. The test does not examine word order, and repeated views of the same data are not independent confirmations.

**Next step.** Preserve this fixed result and qualify an analytical allocation-mean control on invented data before any additional native application. Use future controls to distinguish explanations, without retuning this cache or reopening reserved text. Finish the separately registered reader audit before more image training.

[Protocol](../experiments/E182_TRAIN_allocation_protocol_v1.md), [summary and all support counts](../results/E182/v1/summary.json), [validation](../results/E182/v1/validation.json), [prior-art review](LR004_WORD_DISTRIBUTION_REVIEW.md), [original prediction comparison](E180_TRAIN_PAGE_CACHE_REPORT.md).
