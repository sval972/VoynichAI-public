# E082 - Dictionary matches survive character redistribution

Completed 2026-09-24. Registered adaptive stress test of the unchanged type-weighted search on modern known-language controls. No Voynich text or native holdout evaluated.

## Plain-language explanation

**Question.** If we jumble letters across words, can our solver still manufacture plausible dictionary matches? A solver that finds real-looking words in disrupted inputs could mislead us if we treat those matches as a translation.

**Approach.** For each of four known-language samples, we made two disrupted versions. Each version keeps exactly the original totals of each letter and the length of every word, but redistributes letters across the word slots. The solver received the same dictionary and search effort as for the natural-text controls. We froze its chosen letter mapping before evaluating a separately jumbled passage.

**Finding.** Dictionary matches still occurred for about 6-21% of evaluation word slots. The natural-text controls had much higher match rates, about 63-84%. Thus these particular disrupted inputs are easier to distinguish than the word-order shuffles in E081, which had exactly identical dictionary scores to their originals. A count of matches by itself remains insufficient: disrupted Hebrew actually obtained more matched distinct letter combinations during search than natural Hebrew, because it contained far more different combinations to try.

**Limit.** The disrupted slots have no assigned translation, so their matches are not measurements of translation accuracy. We tested only two disruptions per language, on already exposed passages from related biblical books. This does not give a calibrated rule for recognizing meaningful text, and it does not favor Hebrew or another language for the manuscript.

**Next step.** Preserve the successful solver controls and their failure cases. The next proposed study returns to the historical evidence gap: whether a documented manuscript dataset actually preserves the terminal letter forms we need to compare. More tuning of this same dictionary score cannot supply that missing evidence.

## Registered design and preserved inputs

The [protocol](../experiments/E082_redistribution_protocol_v1.md) and [registration](../data/metadata/E082_preregistration.json) precede control generation. Every control retains all character totals, the alphabet, slot identities, and the exact sequence of word lengths. It does not retain word-level repetition patterns or the number of distinct letter bags. A bag is the multiset of letters in a word, disregarding their order.

Eight controls each receive four unchanged initial keys and 50,000 proposals per start: 32 starts and 1.6 million proposals. The fitting dictionary, type objective, optimizer and proposal seeds match E076 U. This is equal effort **per control**; two controls per language have twice the total pooled search budget of one natural reference. Reused seeds and shared passages create dependence, not independent replications.

Selection maximizes estimation type hits, breaking ties by lower start. Selected keys were frozen before separately seeded evaluation controls were generated. The estimation source is E071's 3,000 words; evaluation uses the already exposed E076 2,000-word interval. A new synthetic transformation is not a new natural-text holdout. No threshold was chosen from these results.

All four new start keys and the fixed E076 U key are evaluated on both natural and redistributed text in both stages. Full metrics and predictions preserve every comparison. Accuracy is recorded only for natural rows with a known target, never for redistributed slots. The inherited original substitution key is not a semantic truth key for disrupted text.

## Selected estimation scores and their denominators

Both columns below use the key selected for their own input. Matching distinct bags is the optimization objective; dividing by the number of distinct bags is necessary when comparing different inputs. For one fixed input, that denominator is constant across keys, so dividing by it would not change which key wins. It changes the comparison between inputs.

| Control | Redistributed matched bags / bags | Natural matched bags / bags | Redistributed matched slots / slots |
|---|---:|---:|---:|
| AR_LETTERS_0 | 246/2684 (9.17%) | 274/833 (32.89%) | 329/3000 (10.97%) |
| AR_LETTERS_1 | 244/2653 (9.20%) | 274/833 (32.89%) | 341/3000 (11.37%) |
| EN_LETTERS_0 | 153/2147 (7.13%) | 241/405 (59.51%) | 335/3000 (11.17%) |
| EN_LETTERS_1 | 149/2114 (7.05%) | 241/405 (59.51%) | 311/3000 (10.37%) |
| HE_FINAL_0 | 478/2296 (20.82%) | 330/778 (42.42%) | 775/3000 (25.83%) |
| HE_FINAL_1 | 480/2306 (20.82%) | 330/778 (42.42%) | 778/3000 (25.93%) |
| LA_EXPANDED_0 | 144/2513 (5.73%) | 320/965 (33.16%) | 262/3000 (8.73%) |
| LA_EXPANDED_1 | 148/2528 (5.85%) | 320/965 (33.16%) | 246/3000 (8.20%) |

The two Hebrew controls score 478 and 480 matched bags, above natural Hebrew's 330. Their denominators are 2,296 and 2,306, versus 778 natural bags. The corresponding fractions are about 21% versus 42%. Raw counts therefore give the wrong comparative impression here. This is not a newly proposed cross-language score; word lengths, dictionaries and alphabet conventions differ across views.

## Selected evaluation results

Every evaluation has 2,000 slots. Unique matches are slots with exactly one dictionary candidate, not certified words. All eight controls have lower occurrence and type match fractions than their corresponding natural reference.

| Control | Redistributed matched slots | Natural matched slots | Redistributed matched bags | Natural matched bags | Redistributed unique matches |
|---|---:|---:|---:|---:|---:|
| AR_LETTERS_0 | 172/2000 (8.60%) | 1265/2000 (63.25%) | 130/1791 (7.26%) | 407/981 (41.49%) | 143 |
| AR_LETTERS_1 | 170/2000 (8.50%) | 1265/2000 (63.25%) | 123/1805 (6.81%) | 407/981 (41.49%) | 150 |
| EN_LETTERS_0 | 164/2000 (8.20%) | 1684/2000 (84.20%) | 94/1613 (5.83%) | 269/418 (64.35%) | 156 |
| EN_LETTERS_1 | 127/2000 (6.35%) | 1684/2000 (84.20%) | 73/1626 (4.49%) | 269/418 (64.35%) | 115 |
| HE_FINAL_0 | 427/2000 (21.35%) | 1407/2000 (70.35%) | 247/1627 (15.18%) | 453/911 (49.73%) | 358 |
| HE_FINAL_1 | 418/2000 (20.90%) | 1407/2000 (70.35%) | 258/1633 (15.80%) | 453/911 (49.73%) | 354 |
| LA_EXPANDED_0 | 153/2000 (7.65%) | 1408/2000 (70.40%) | 84/1719 (4.89%) | 411/913 (45.02%) | 120 |
| LA_EXPANDED_1 | 163/2000 (8.15%) | 1408/2000 (70.40%) | 81/1712 (4.73%) | 411/913 (45.02%) | 131 |

These observed separations describe this fixed control family only. We do not fit a shared threshold, report a significance level, or claim rejection of all nonlanguage processes. E081 already supplies an exact collision family that no order-blind dictionary threshold can separate.

## What optimization adds on the same disrupted input

The following paired differences compare the selected redistributed key with the fixed natural E076 U key on the **same** redistributed input. Both keys use the same dictionary and denominator. Positive values mean the new optimized key makes more matches.

| Control | Estimation type-hit difference | Evaluation type-hit difference | Evaluation occurrence-hit difference |
|---|---:|---:|---:|
| AR_LETTERS_0 | +102 | +20 | +16 |
| AR_LETTERS_1 | +85 | +11 | -1 |
| EN_LETTERS_0 | +51 | +4 | -2 |
| EN_LETTERS_1 | +37 | -20 | -34 |
| HE_FINAL_0 | +100 | -35 | -11 |
| HE_FINAL_1 | +98 | -21 | -5 |
| LA_EXPANDED_0 | +43 | -5 | -32 |
| LA_EXPANDED_1 | +47 | +16 | +21 |

All eight optimized keys increase estimation type matches. On evaluation, type differences are positive in four controls and negative in four; occurrence differences are positive in two and negative in six. The search's additional estimation matches thus do not consistently transfer even to another disruption from the same source. This is a finite optimization diagnostic, not an estimate of a population false-positive rate.

## Interpretation, scope and next decision

Observation: matching words remain abundant in some disrupted controls, and correct denominators separate every fixed control here from its natural reference. Inference: a raw dictionary objective can reward input diversity and adaptation to disrupted estimation data; successful control-key recovery alone is not sufficient validation of a manuscript reading.

No language identity, historical cipher mechanism, plant identification or sound mapping follows. These four views are modern editions of related biblical books, not diverse independent historical genres. Redistribution changes within-word repetition and may make rejection easier than more plausible copying or encoding mechanisms. Two controls per view provide limited coverage. Natural evaluations were previously exposed; no independent confirmation is claimed.

The [E083 design brief](../experiments/E083_design_brief.md) proposes a bounded historical-source readiness audit, beginning with the deferred BiblIA lead and the specific unresolved Vienna / BL Or.10037 gates. It is not yet registered or executed. Preserve E011/E017's existing native context results rather than repeating that question with another predictor. Broader decoder controls and an independently supported botanical anchor remain possible later lanes, each requiring a frozen discriminating prediction.

## Verification and preservation

[Independent validation](../results/E082/v1/validation.json): 10 scientific tests pass; all 1,600,000 proposals, 13,462 greedy candidate swaps, and 457,344 accepted steps replayed using the separate string-bag implementation. The count-vector audit independently reconstructs 400,000 prediction rows, 160 metric rows, 40,000 source slots and 173,310 character-permutation positions. All 3,586 prior sealed hashes pass. Output storage before validation is 35,964,267 bytes, below the 500 MB cap.

All eight controls and all search starts are retained. No native holdout, GPU, Azure, reset redemption, publication or external contact. No active experiment remains.
