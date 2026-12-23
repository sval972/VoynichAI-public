# E077 - Agreement is not reliable translation confidence

Completed 2026-09-24. Adaptive diagnostic using already exposed E076 constructed controls; no new search or native text.

## Plain-language explanation

A solver can find different alphabets that earn the same score. We kept all equally best alphabets found in the previous experiment, then asked the decoder to stay silent when those alphabets disagreed. We also tried a stricter rule: output a word only when every alphabet produces exactly the same single dictionary choice.

That stricter rule reduced mistakes, but did not eliminate them. On the 2,000-word Hebrew check it still produced 75 wrong words among 932 answers. Every one of these errors occurred because the true word was missing from our small fitting dictionary. The available letters happened to form a different, listed word. A single possible dictionary answer therefore does not prove it is the intended answer.

We also found an important qualification to the previous success: the correct Hebrew alphabet was selected, but another equally scoring alphabet exchanged two letters. The final-letter constraint did not remove that uncertainty. Agreement alone discarded 35 correct Hebrew readings while preventing only one wrong reading. Being more cautious does not automatically improve the accuracy of the remaining answers.

Next we will enlarge the dictionary using additional fitting passages, keep the keys unchanged, and test on a fresh passage. This will show how much of the remaining failure comes from missing vocabulary rather than the alphabet itself. None of these results identifies Voynich's language.

## Method and finite-pool limits

[Protocol](../experiments/E077_tied_key_uncertainty_protocol_v1.md) and [registration](../data/metadata/E077_preregistration.json) fix three policies before this diagnostic: primary E076 frequency output; unanimous non-unknown frequency output; and unanimous identical singleton candidate. The last two abstain otherwise. Pools contain all distinct mappings among found maximum-estimation-score runs within each arm/view. They are not an exhaustive solution set or a probability distribution. Repeated runs of one key do not create independent evidence.

| Arm/view | Maximum-score runs | Distinct keys | Stable symbols | Variable symbols | True key included |
|---|---:|---:|---:|---:|---|
| U Arabic | 2 | 1 | 37 | 0 | yes |
| U English | 4 | 4 | 23 | 3 | yes |
| U Hebrew | 4 | 2 | 25 | 2 | yes |
| U Latin | 4 | 1 | 23 | 0 | yes |
| C Hebrew | 4 | 2 | 25 | 2 | yes |

There are no stable-wrong symbols in these five pools. This follows from true-key inclusion and does not estimate the probability that an unknown real-text pool includes the truth. Full mapping sets are in symbols.json.

## Existing evaluation interval

All rows concern the same 2,000 words per view. Observed precision is correct/emitted; coverage is emitted/2,000. Abstentions are retained as failures to read a word, not removed from overall recovery.

| View | Policy | Emitted | Correct | Wrong | Observed precision | Coverage |
|---|---|---:|---:|---:|---:|---:|
| AR_LETTERS | primary | 1265 | 1179 | 86 | 93.20% | 63.25% |
| AR_LETTERS | consensus | 1265 | 1179 | 86 | 93.20% | 63.25% |
| AR_LETTERS | singleton | 1111 | 1076 | 35 | 96.85% | 55.55% |
| EN_LETTERS | primary | 1684 | 1657 | 27 | 98.40% | 84.20% |
| EN_LETTERS | consensus | 1684 | 1657 | 27 | 98.40% | 84.20% |
| EN_LETTERS | singleton | 1563 | 1549 | 14 | 99.10% | 78.15% |
| HE_FINAL | primary | 1407 | 1203 | 204 | 85.50% | 70.35% |
| HE_FINAL | consensus | 1371 | 1168 | 203 | 85.19% | 68.55% |
| HE_FINAL | singleton | 932 | 857 | 75 | 91.95% | 46.60% |
| LA_EXPANDED | primary | 1408 | 1367 | 41 | 97.09% | 70.40% |
| LA_EXPANDED | consensus | 1408 | 1367 | 41 | 97.09% | 70.40% |
| LA_EXPANDED | singleton | 1167 | 1154 | 13 | 98.89% | 58.35% |

C Hebrew exactly matches U Hebrew for all three policies. The English pool changes rare-letter assignments but its disagreements on this interval only affect positions where the primary already abstains; consensus therefore leaves its output counts unchanged. Hebrew consensus loses 35 correct words and avoids one wrong word: precision falls from 85.50% to 85.19%. Singleton filtering raises observed precision but reduces coverage substantially.

All singleton errors are out-of-vocabulary targets: Arabic 35, English 14, Hebrew 75, Latin 13. No target present in the union of dictionary candidates remains wrongly emitted by this policy. This is an exact audit of these controls, not a guarantee for a search pool that omits the correct key.

## Interpretation and next decision

Observation: integer-score ties preserve distinct English and Hebrew alphabets, and every stricter policy retains some false readings. Inference: a dictionary-derived uniqueness claim is conditional on dictionary completeness and key adequacy. It cannot serve alone as translation confidence. Wrong singleton matches provide explicit counterexamples, independent of semantic judgment.

The next bounded study is [fitting vocabulary expansion](../experiments/E078_design_brief.md), using frozen keys and fresh evaluation passages. Contextual choice among genuine anagrams is a separate question. Before any native reading claim, the program still needs wrong-language/nonlanguage rejection, historical source suitability, defensible glyph units, and a fixed mechanism predicting unseen text.

## Verification

[Independent validation](../results/E077/v1/validation.json): five tests; five pools reconstructed from all 32 search outputs; 50,000 independent count-vector candidate checks; 25,000 complete output rows; 30 summary rows; 150 block rows; all 25,000 primary predictions match E076 exactly. All 3,178 prior sealed hashes remain intact. Native holdouts remain closed; no GPU/Azure or persistent process.
