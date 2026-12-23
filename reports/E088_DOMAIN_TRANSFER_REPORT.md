# E088 — Known-key domain transfer

Completed 2026-09-27, America/Chicago. This is a supplied-language, known-key control; no Voynich text was decoded.

## Plain-language explanation

We asked a deliberately easier question than deciphering Voynich: if we already know the language and the correct letter key, can our method unscramble words from unfamiliar books?

Each model learned from20,000 words. One learned from biblical text; the other from fitting passages of the new natural-history book or herbal. Both attempted exactly the same reserved passages. The new-source model did better in every tested source group. Knowing the key was still not enough: the Latin model left many words unanswered and gave73 wrong answers. The English herbal was easier for this particular setup, but that says nothing about which language Voynich uses.

English word order helped resolve some ambiguous words. Latin word order helped very little. We next need to check whether choosing fitting material more broadly changes these results and how much repeated phrasing helps the herbal model. Neither a plausible word nor a unique dictionary match is proof of a correct reading.

## Frozen comparison

[Protocol](../experiments/E088_domain_transfer_protocol_v1.md) fixes equal fitting budgets, E087 views, known identity key, unchanged frequency/context decoder and source-group query quotas. Models were frozen before reserved query tokenization. Latin queries contain250 words from each of7 evaluation books (1,750 total); English30 words from each of65 entries (1,950 total). All quotas were met. Calibration groups remain unused.

Context resets at paragraphs/verses, excluded-word gaps and32-word caps. Dictionaries contain fitting words only. Empty candidate sets remain UNK, and true target words are never inserted. These are within-work prefixes, not randomly sampled independent language datasets.

| Query / fitting source | Correct candidate present | Frequency correct | Context correct | Context wrong | Abstained |
|---|---:|---:|---:|---:|---:|
| Latin / new source | 986 / 1,750 | 967 | 969 | 73 | 708 |
| Latin / Bible | 767 / 1,750 | 735 | 733 | 76 | 941 |
| English / new source | 1,828 / 1,950 | 1,797 | 1,820 | 15 | 115 |
| English / Bible | 1,353 / 1,950 | 1,326 | 1,328 | 47 | 575 |

New-source context recovery exceeds biblical-model recovery in all7 Latin and all65 English query groups. The new Latin model improves236 words; the English model improves492. Groups share the same work and model, so this is descriptive consistency, not72 independent experimental replications. First20,000 fitting prefixes are not thematically balanced; this is a fixed diagnostic, not an optimal vocabulary comparison.

## Word-order references

Nine token-record shuffles within each fixed segment preserve words, candidates and unigram predictions while disrupting adjacency.

| Query / fitting source | Actual context gain over frequency | Nine shuffled gains |
|---|---:|---|
| Latin / new source | +2 | 0, 0, +1, -1, 0, +2, 0, 0, -1 |
| Latin / Bible | -2 | -7, -8, -10, -8, -7, -9, -4, -10, -7 |
| English / new source | +23 | -1, +1, -1, -2, -1, -1, +1, +4, +1 |
| English / Bible | +2 | +5, -7, -1, -6, -1, 0, -6, -4, -2 |

Only the new English model shows a clearly larger positive gain than all its shuffled references. New Latin ties its best shuffled gain; biblical English is below one reference. Biblical Latin actual order is less harmful than its shuffled references but still loses two correct words. No threshold, significance test, language ranking or general rejection claim follows.

Wrong singleton candidates remain:43 new-Latin,36 biblical-Latin,6 new-English and22 biblical-English query words have exactly one available but incorrect candidate. Context cannot repair these missing-target cases.

## Verification and exposure

[Independent verifier](../tools/verify_domain_transfer.py) reconstructs fitting/query selections, gap/cap segments, counts/transitions, count-vector candidates, permutations and full exact-rational paths. All74,000 prediction rows,3,180 exact paths,1,440 source-group summaries,13 tests and4,216 prior unique hashes pass. [Validation](../results/E088/v1/validation.json).

Query selection reached19 Latin and96 English paragraphs. All word spans in reached paragraphs are logged as exposed, including words beyond a selected prefix. No fixed-alphabet exclusions occurred in those reached paragraphs. Unvisited paragraphs and calibration groups have no new feature summaries. Native train/validation/test boundaries remain unchanged and holdouts closed.

## Interpretation and next step

Observation: fitting source strongly changes attainable known-key recovery. Inference: biblical-only calibration is inadequate for evaluating a proposed natural-history reading. Hypothesis: broader fitting coverage may help Latin; repeated descriptive templates may make English herbal prefixes comparatively easy. These hypotheses require the next registered diagnostic, not a retroactive explanation accepted as fact.

The [next brief](../experiments/E089_design_brief.md) separates fitting breadth from fitting size and audits repeated sequences. Hebrew/Arabic controls remain limited by their previously documented source gates.
