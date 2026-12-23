# E092 — Selection-aware ranks and abstention-only counterexamples

Completed 2026-09-27, America/Chicago. Exact arithmetic audit of sealed E091 outputs; no new text, model training or native evaluation.

## Plain-language explanation

We checked two ways an apparently good score could mislead us. First, if we choose whichever model looks best, that same choice must be allowed for the shuffled reference passages. Doing this weakens three results; one English passage no longer beats all99 references.

Second, we replaced every possible word with an “unknown” answer while keeping passage lengths. Surprisingly, this empty-answer setup has a higher raw score than the natural passage in301 of648 comparisons. It reads nothing at all. The order-reference test handles it correctly: every shuffle ties, so it shows no order evidence.

The lesson is concrete: score size alone is unsafe, and reference tests must include the choices made by the researcher. Next we will make the reference passages harder by preserving the exact short-word/long-word pattern. That will test whether our order evidence is more than a word-length effect.

## Exact fixed-family selection

The [protocol](../experiments/E092_selection_score_protocol_v1.md) freezes the three models and100 E091 orders. For each source group and position, we reconstruct each model's exact ratio R=P_C/P_U and select its maximum across PREFIX/BALANCED/BIBLE. This selection is repeated separately for each reference order.

The naive rank freezes the actual-order winning model before assessing references. The selection-aware rank compares each reference's own three-model maximum with the actual maximum. It cannot have a smaller numerator: a reference maximum is at least its score under the actual winner. All216 group/position comparisons satisfy this inequality.

| Query / position | Groups | Naive beats all99 | Selection-aware beats all99 | Ranks weakened |
|---|---:|---:|---:|---:|
| Latin / beginning | 7 | 7 | 7 | 0 |
| Latin / middle | 7 | 6 | 6 | 0 |
| Latin / ending | 7 | 6 | 6 | 1 |
| English / beginning | 65 | 65 | 65 | 0 |
| English / middle | 65 | 65 | 65 | 0 |
| English / ending | 65 | 64 | 63 | 2 |

The changed rank numerators (out of100) are Latin book32 ending6→12; English entry054 ending2→4; and English entry121 ending1→3. These are conditional reference ranks, not probabilities of mistranslation. The correction covers exactly these three fixed models, not arbitrary language/key/preprocessing searches or previous adaptive research decisions.

## Abstention-only certificate

Let N be tokens, J nonempty query segments, and B the model's fitted BOS count. UNK has no fitted occurrences or outgoing transitions. For an all-UNK candidate graph, every noninitial transition equals its unigram probability, while each segment's first transition contributes an extra factor20/(B+20). Thus:

R_UNK = (20/(B+20))^J,

S_UNK = J log(20/(B+20)) / N.

The result depends only on segment counts/lengths and the model's BOS count. Every permutation is identical, so its rank is100/100. Empty groups would have no normalized score; none occurs here. This is a candidate-graph certificate, not a claim that every such graph arises from plausible encrypted language.

Exact decoder checks confirm the formula for312 distinct model/position/segment-length cases. Against natural E091 scores, the all-UNK score is higher in301 comparisons, lower in347 and equal in0. It is higher in62 of63 Latin model/position/group comparisons. Poorly matched models can penalize observed word transitions more than the uninformative UNK chain, making absolute score comparisons misleading. No cutoff is fitted to fix this after the fact.

## Verification and next step

Independent products of per-segment ratios reproduce216 selection rows,21,600 per-order model selections,648 abstention certificates and312 exact decoder checks. Twelve scientific tests and4,858 prior unique hashes pass. [Validation](../results/E092/v1/validation.json).

Native holdouts remain closed. The next registered test preserves word length at every position while shuffling candidate records, and repeats the fixed model selection within each reference. It will test a stronger structural alternative without changing dictionaries or scoring parameters.
