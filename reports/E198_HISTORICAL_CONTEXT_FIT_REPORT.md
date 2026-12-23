# E198 — Matched horizontal-context readers on historical practice lines

2026-10-04. Adaptive known-script FIT engineering; no native/CAL/FINAL/unselected/author-test exposure.

## Result

The wider named configuration improves beam character error in every FIT source and meets the fixed50% source-fit target in each. Both configurations beat their own wrong-label controls in every source. Wider generated-background refusal fails: one background produces one character under each decoder. Joint readiness therefore remains **FAIL**. This is an engineering improvement, not a physical glyph certification or a Voynich reading.

Both readers have7,696 parameters, identical seed191003 initialization and unchanged training/data/targets/geometry/optimizer/budgets. Horizontal dilation changes the near7-column span to wide15 columns; sparse support and padding also change. All176 practice lines/four sources/92original+84added punctuation targets,528 source views and all600 rounds are retained. Four paired/mispaired near/wide arms complete38,400 updates each/153,600 total. No lexicon/language model or favorable-checkpoint selection enters the endpoint.

## Every historical arm and source

| Arm | Decoder | fit01 CER % | fit02 CER % | fit03 CER % | fit04 CER % | Equal-source CER % |
|---|---|---:|---:|---:|---:|---:|
| paired_near | greedy | 45.240101 | 53.125000 | 52.430556 | 26.200873 | 44.249133 |
| paired_near | beam32 | 43.639427 | 50.852273 | 50.694444 | 24.017467 | 42.300903 |
| mispaired_near | greedy | 85.678180 | 81.676136 | 84.375000 | 77.729258 | 82.364644 |
| mispaired_near | beam32 | 81.802864 | 79.332386 | 81.018519 | 75.545852 | 79.424905 |
| paired_wide | greedy | 37.405223 | 46.164773 | 45.370370 | 18.995633 | 36.984000 |
| paired_wide | beam32 | 35.214827 | 45.454545 | 43.402778 | 18.340611 | 35.603190 |
| mispaired_wide | greedy | 83.656276 | 85.724432 | 82.638889 | 78.820961 | 82.710139 |
| mispaired_wide | beam32 | 81.297388 | 80.468750 | 80.092593 | 76.200873 | 79.514901 |

| Source | Lines | Reference codepoints |
|---|---:|---:|
| fit01 | 73 | 1187 |
| fit02 | 48 | 1408 |
| fit03 | 41 | 864 |
| fit04 | 14 | 458 |

Equal-source beam CER decreases from42.3009% to35.6032%, about6.70 percentage points. These are adaptive practice results, not estimates for unfamiliar manuscripts. Wrong-label wide beam remains79.5149%, and near reproduces the old E191 pixel control exactly. All original/added subsets and complete48-role metrics remain saved; a source macro is not pooled character weighting or independent-hands evidence.

## Every generated-background arm

Each arm/decoder faces the same80 generated backgrounds. Natural-paper refusal remains unqualified: E175 has zero qualified natural blank examples.

| Arm | Decoder | Nonempty outputs /80 | Decoded codepoints |
|---|---|---:|---:|
| paired_near | greedy | 3 | 6 |
| paired_near | beam32 | 5 | 8 |
| mispaired_near | greedy | 0 | 0 |
| mispaired_near | beam32 | 0 | 0 |
| paired_wide | greedy | 1 | 1 |
| paired_wide | beam32 | 1 | 1 |
| mispaired_wide | greedy | 0 | 0 |
| mispaired_wide | beam32 | 0 | 0 |

| Registered predicate | Result |
|---|---|
| primary_context_improvement_pass | PASS |
| primary_correspondence_pass | PASS |
| source_fit_pass | PASS |
| generated_background_refusal_pass | FAIL |
| joint_engineering_pass | FAIL |

## Verification and interpretation

All55 scientific fixtures pass. Independent source/target reconstruction verifies176 literal targets/528views; original E172 feature arrays remain bit-exact. Every153,600 update/31full parameter-and-optimizer states/1,024endpoint emissions replays exactly with separately orchestrated functionalTorch/CPUdoubleCTC and independent NumPy seed generation. Torch primitives/Adam remain shared; E196 supplied direct numerical/finite-direction qualification. All2,048 outputs,4,096 explicit CTC graph probabilities and every pruned beam lowerbound pass the frozen audit. The beam algorithm is shared, its graph probabilities/bounds independently checked.

Exact E191 near reproduction passes76,800 updates/31states/512emissions. Metrics/predicates/subsets and all source/background rows reconstruct. Guarded primary and full audit finish without new storage events. Full checkpoints and original negative results remain; no source label, tokenization, model endpoint or tolerance changed.

The same-parameter comparison supports a benefit for this wider configuration on this practice set. It does not prove that context alone causes all omissions, that15columns are optimal, that real glyph labels are correct or that unseen-source performance improves. E174's exposed calibration failures remain, with no model selection/threshold/label changes using CAL. No Azure, reset, publication or contact occurred.

## Plain-language explanation

**Question.** Does looking farther sideways help the character reader understand the same practice handwriting?

**Approach.** We trained narrow and wider readers with the same number of parameters, starting values, examples and training budget. We also trained each with deliberately wrong labels as controls, then independently repeated every update and check.

**Findings.** The wider reader makes fewer character errors in all four practice sources. Its average error falls from42.3% to35.6%. It still invents a character on one blank example, so it fails the full readiness test.

**Limits.** These are examples used for development. They do not show success on unfamiliar writing, certify Voynich letter shapes, identify a language or translate the manuscript. Roughly a third of practice characters are still wrong.

**Next step.** Preserve this endpoint and its failures. A separately registered exact error diagnosis can check whether wider context reduced omissions or changed other mistakes. Continue mechanism/representation and TRAIN-only research; do not tune on the already exposed calibration set or call this a decipherment.

[Protocol](../experiments/E198_context_FIT_protocol_v1.md), complete metrics, [predicates](../results/E198/v1/summary.json), independent validation, [previous reader](E191_HISTORICAL_PIXEL_FIT_REPORT.md).
