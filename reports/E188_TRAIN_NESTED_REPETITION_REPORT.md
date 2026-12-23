# E188 — TRAIN line concentration and adjacency give different results

2026-10-04. Adaptive exploratory TRAIN diagnosis; no independent semantic confirmation, language identification or translation.

## Question and fixed controls

E182/E185 show page concentration, but their complete cache score ignores word order. E188 asks whether identical complete words cluster within lines after fixing each page's vocabulary, and whether immediate repetition differs after fixing each line's vocabulary. The six sealed E180TRAINarchives retain original literal words, loci, tokenindices, page/leaf/fold, length and uncertainty views. Four boundary roles single/first/interior/last are derived from unchanged line slots.

Page allocation permutes labeled occurrences within page×length×role; line allocation within locus×length×role. All slots and immobile strata remain. All-pair identity counts every unordered same-line pair; adjacency counts immediate same-line neighbors. No crossline pair, selected word, edit-distance window or lexical meaning enters. Exact rational expected counts are qualified by E187; each scope has999fixed donor permutations. Two-sided tails compare absolute deviations from the rational mean with exact inclusive ties, using(1+extreme)/1000. Holm correction applies to12contrasts acrossfourdistinct canonical archives; three identical ITrepresentations reuse calculations without independent replication claims.

## Complete outcomes

| View | Control | Statistic | Observed | Exact mean | Observed minus mean | Raw two-sided tail | Holm-adjusted tail |
|---|---|---|---:|---:|---:|---:|---:|
| ZL_strict-v1 | page | all_pairs | 207 | 184.564099958 | 22.435900042 | 0.061000 | 0.549000 |
| ZL_strict-v1 | page | adjacent | 50 | 48.282322047 | 1.717677953 | 0.823000 | 1.000000 |
| ZL_strict-v1 | line | adjacent | 50 | 55.483333333 | -5.483333333 | 0.260000 | 1.000000 |
| ZL_uncertain-split-v1 | page | all_pairs | 453 | 383.736137967 | 69.263862033 | 0.001000 | 0.012000 |
| ZL_uncertain-split-v1 | page | adjacent | 96 | 88.269424497 | 7.730575503 | 0.374000 | 1.000000 |
| ZL_uncertain-split-v1 | line | adjacent | 96 | 104.047619048 | -8.047619048 | 0.193000 | 1.000000 |
| ZL_uncertain-join-v1 | page | all_pairs | 345 | 283.885070791 | 61.114929209 | 0.001000 | 0.012000 |
| ZL_uncertain-join-v1 | page | adjacent | 84 | 71.348675301 | 12.651324699 | 0.109000 | 0.872000 |
| ZL_uncertain-join-v1 | line | adjacent | 84 | 88.173809524 | -4.173809524 | 0.454000 | 1.000000 |
| IT_strict-v1 | page | all_pairs | 563 | 460.841997244 | 102.158002756 | 0.001000 | 0.012000 |
| IT_strict-v1 | page | adjacent | 119 | 108.962044013 | 10.037955987 | 0.281000 | 1.000000 |
| IT_strict-v1 | line | adjacent | 119 | 130.228571429 | -11.228571429 | 0.121000 | 0.872000 |
| IT_uncertain-split-v1 | page | all_pairs | 563 | 460.841997244 | 102.158002756 | 0.001000 | 0.012000 |
| IT_uncertain-split-v1 | page | adjacent | 119 | 108.962044013 | 10.037955987 | 0.281000 | 1.000000 |
| IT_uncertain-split-v1 | line | adjacent | 119 | 130.228571429 | -11.228571429 | 0.121000 | 0.872000 |
| IT_uncertain-join-v1 | page | all_pairs | 563 | 460.841997244 | 102.158002756 | 0.001000 | 0.012000 |
| IT_uncertain-join-v1 | page | adjacent | 119 | 108.962044013 | 10.037955987 | 0.281000 | 1.000000 |
| IT_uncertain-join-v1 | line | adjacent | 119 | 130.228571429 | -11.228571429 | 0.121000 | 0.872000 |

Three of four distinct representations have excess within-line all-pair repetition under the page control, with rawtails.001 and adjustedtails.012. Strict ZL does not pass:207pairs versus184.564expected, raw.061/adjusted.549. The broader ZLsplit/join samples and ITdiffer in selected loci and tokenization; their contrast does not isolate spacing causally. Results should not be described as universal or as independent replications across identical ITviews.

No adjacency contrast passes the fixed correction. Page-control observed adjacency is above its mean in allfourdistinct views; line-control observed adjacency is below its mean in allfour, but neither direction yields a family-adjusted departure at.05. This does not establish absence of word-order structure, grammar, near-copying or repetition at other distances. Literal adjacency is a narrow statistic and conditioned support is limited. Do not rescue the negative contrasts with new thresholds, selected words or added permutations in this experiment.

## Support and verification

| View | Control | Slots | Word-movable slots | Lines | Lines with movable slots | Adjacent slots with any movable endpoint |
|---|---|---:|---:|---:|---:|---:|
| ZL_strict-v1 | page | 5682 | 5164 | 682 | 677 | 4936 |
| ZL_strict-v1 | line | 5682 | 2848 | 682 | 574 | 3979 |
| ZL_uncertain-split-v1 | page | 11044 | 10430 | 1216 | 1209 | 9760 |
| ZL_uncertain-split-v1 | line | 11044 | 5657 | 1216 | 1055 | 7888 |
| ZL_uncertain-join-v1 | page | 10237 | 9596 | 1211 | 1202 | 8959 |
| ZL_uncertain-join-v1 | line | 10237 | 4966 | 1211 | 1018 | 7007 |
| IT_strict-v1 | page | 14251 | 13647 | 1575 | 1567 | 12626 |
| IT_strict-v1 | line | 14251 | 7472 | 1575 | 1385 | 10323 |
| IT_uncertain-split-v1 | page | 14251 | 13647 | 1575 | 1567 | 12626 |
| IT_uncertain-split-v1 | line | 14251 | 7472 | 1575 | 1385 | 10323 |
| IT_uncertain-join-v1 | page | 14251 | 13647 | 1575 | 1567 | 12626 |
| IT_uncertain-join-v1 | line | 14251 | 7472 | 1575 | 1385 | 10323 |

Movable endpoint support does not imply that a statistic can vary; complete stratum counts and actual sampled ranges remain in the results. The line-control all-pair count is invariant, serving as a correctness control rather than another significance test. The finite sample tails have.001resolution; they are conditional Monte Carlo references, not exact enumerated probabilities or probabilities that a historical explanation is true.

18scientific fixtures pass. The independent verifier reconstructs all six TRAINgeometries/hashaliases and8uniqueallocation ledgers (7,992draws), every full occurrence permutation and stratum constraint,15,984 integer scores (both statistics per draw),16exactrationalmeans, mobility, all12tails and separately rankedHolm correction. It counts word equality directly over position pairs and computes mean pair equality from allowable donor-position pairs without importing production pair/scoring/contrast/Holm helpers. Priorsealed hashes are unchanged. The same declared RNGrecipe is replayed, not a second independent RNG. No newstorageerrors, globalcorpus parsing, source acquisition or held-out/CAL/FINALexposure. ExistingE180poor global-LEX comparisons and E177/E174readerfailures remain unchanged.

## Interpretation

The supported TRAIN finding is a line-level concentration beyond the named page/length/role control in three distinct representations. Potential explanations include topic, grammar, line layout, writing procedure, copying or transcription. Boundary roles and lengths are explicitly conditioned; physical scribal/source independence remains uncertain. This test cannot select among those historical explanations. Structural fit is not a reading, and the stricter sample's nonsignificant result must remain visible.

## Plain-language explanation

**Question.** Do repeated words prefer the same line, and do they particularly prefer being directly next to one another?

**Approach.** We rearranged the existing training words under fixed rules. One comparison keeps a page's words fixed; another keeps each line's words fixed. We preserve word lengths and line-end roles, compare with an exactly calculated average and correct for the number of comparisons.

**Findings.** Three of the four distinct text versions have more same-line repeated-word pairs than the page control expects. The strict ZLsample does not meet the chosen threshold. None of the immediate-neighbor tests meets the corrected threshold. Clustering by line and clustering directly side by side are therefore different findings here.

**Limits.** This does not tell us what a word means or prove a particular way of writing. The text versions contain different material, and the immediate-neighbor test could miss other kinds of order. The results are exploratory training evidence, not a fresh test on reserved pages.

**Next step.** Keep these controls and negative results fixed. Use the new distinction to require future structural models to explain page/line organization separately from adjacency. In parallel, qualify a pixel-based reader numerically before any GPUtraining; recognition and translation remain separate gates.

[Protocol](../experiments/E188_TRAIN_nested_pairs_protocol_v1.md), [independent validation](../results/E188/v1/validation.json), complete scores/ledgers/support, [E187qualification](E187_NESTED_REPETITION_QUALIFICATION_REPORT.md), [pixel-operation design](../experiments/E189_design_brief.md).
