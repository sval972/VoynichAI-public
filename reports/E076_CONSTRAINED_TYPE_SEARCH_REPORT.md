_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E076 - Type weighting and a Hebrew final-form constraint

Completed 2026-09-24 (America/Chicago). Adaptive development on constructed known-language ciphers. No Voynich text or main holdout was used.

## Plain-language explanation

We asked whether repeated words were misleading our cipher solver. Previously, one wrong Hebrew alphabet won points by turning a few frequently repeated words into other dictionary words. This time, each distinct scrambled spelling counted once, so repetition could not dominate the score.

The selected solver recovered every letter of the artificial Arabic, Hebrew and Latin alphabets. English recovered 23 of 26 letters, with rare-letter uncertainty remaining. Arabic word recovery rose from 18 to 1,179 correct words on the same 2,000-word check. This is a substantial improvement in the test machinery, not a reading of the Voynich manuscript: we supplied the source language, its alphabet and a matching dictionary.

We also tested your Hebrew final-letter clue. Trying all four structurally possible final-letter groups selected the correct group and alphabet using only the estimation score. However, the unconstrained Hebrew solver already recovered that alphabet, so this experiment does not show an extra recovery benefit from the constraint. Nor does it establish that Voynich is Hebrew.

Even a perfect alphabet did not recover every word. Missing vocabulary and different words sharing the same letters still cause errors. Next we will examine disagreement between equally scoring keys and test whether refusing ambiguous readings reduces mistakes.

## Registered design

[Protocol](../experiments/E076_constrained_type_search_protocol_v1.md) and [registration](../data/metadata/E076_preregistration.json) precede computation. U used four starts in each of four supplied orthographic views. C used all four E075 estimation-feasible Hebrew final sets, four starts each. Each start used 50,000 proposals and the fixed numerical temperature schedule, then the registered greedy phase. Total: 32 starts and 1.6 million proposals.


## Results

| Supplied view | O correct letters | U correct letters | O correct words / 2,000 | U correct words / 2,000 | True-key frequency decoder | True-word dictionary coverage |
|---|---:|---:|---:|---:|---:|---:|
| Arabic | 6/37 | 37/37 | 18 | 1,179 | 1,179 | 1,217 |
| English | 26/26 | 23/26 | 1,661 | 1,657 | 1,661 | 1,674 |
| Hebrew | 23/27 | 27/27 | 1,154 | 1,203 | 1,203 | 1,306 |
| Latin | 23/23 | 23/23 | 1,367 | 1,367 | 1,367 | 1,392 |

All counts come from selected evaluation rows in evaluation.json. The true-key decoder still selects the most frequent fitting word among anagrams; its column is not a guarantee of maximum possible word recovery. Dictionary coverage counts targets present among the candidates and is a separate ceiling.


The U estimation type scores across starts were Arabic 274/98/274/114, English 241/241/241/241, Hebrew 330/330/330/330, and Latin 320/320/320/320. Equal scores do not establish identical or uniquely identified keys. Their finite-pool ambiguity is reserved for E077.

The four C branches scored 277, 285, 273 and 330, respectively, with each branch's four starts reaching that branch's score. Branch 3/start 0 was selected by estimation score and the preregistered tie rule. Its 27/27 key and 1,203 correct evaluation words match U Hebrew. Both have zero final-count violations; O Hebrew has four violations on this interval. C used sixteen starts against U Hebrew's four: no equal-compute superiority claim is supported.

## Interpretation and limits

Observation: the fixed type-weighted procedure finds selected exact Arabic, Hebrew and Latin keys in these controls. Inference: repetition-sensitive scoring was an important practical obstacle in this setting. The objective and its temperature units changed together; these results do not isolate a general causal effect of weighting independent of optimization dynamics.

The method remains conditioned on supplied source language, script inventory, modern related Bible editions, fixed normalization, artificial one-to-one substitution and arbitrary within-word letter order. This is neither an open-set language detector nor a validated historical cipher model. English regresses slightly on the fresh interval despite equal estimation type scores. Vocabulary gaps and anagram ambiguity remain even with exact keys. Reused random seeds and small numbers of starts do not justify independent-replicate significance claims.

## Verification and preservation

[Validation](../results/E076/v1/validation.json): 36 tests; all 1,600,000 proposals, 363,942 rejected pair draws, 10,902 greedy scores and 527,949 accepted states independently replayed. Starting keys, partitions and selection rules were independently reconstructed. Checked 20,000 token IDs, 180,000 predictions, 360 block rows and 3,012 prior sealed hashes. Main native holdouts remain closed. Figure values and visual layout were reviewed. No GPU or Azure resources were used.

Next: [E077 tied-key uncertainty and abstention design](../experiments/E077_design_brief.md). All earlier objectives, failures and source versions are preserved.
