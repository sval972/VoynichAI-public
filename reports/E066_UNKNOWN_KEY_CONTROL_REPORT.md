_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E066 - Recovering hidden keys in controlled anagram ciphers

## Plain-language explanation

This time we did not give the search the letter key. We replaced the letters of known texts with unfamiliar symbols and allowed the letters inside each word to be scrambled. The search saw only these scrambled word bags and a separate fitting dictionary. It tried to find a consistent letter key that made more words match the dictionary.

A starting guess based on letter frequencies recovered every letter of the key in all four controls: Arabic, English, Hebrew and Latin. This is a real success of the controlled search pipeline. Starting from random guesses was much less reliable: only one of twelve random starts recovered the key; the others became stuck. We kept every failure.

Some wrong solutions still looked deceptively promising by dictionary score. One wrong English key matched4,395 of12,000 words to dictionary entries yet recovered zero correct target words. A wrong Hebrew key matched4,569 words yet also recovered zero. These are wrong readings, not translations, despite thousands of dictionary matches.

The experiment does not decipher Voynich. Here we knew the language-specific dictionary, alphabet, word boundaries and exact kind of scrambling. We supplied no key to the optimizer, but these other advantages matter. The next project step returns to a separate question about how a copying-and-editing generator produces Voynich-like structure; this control pilot will remain available without tuning it on the manuscript.

## Frozen setup and separation

The [protocol](../experiments/E066_unknown_key_protocol_v1.md) was registered before encryption and search outcomes. Four PRIMARY views were fixed previously in E056: AR_LETTERS, EN_LETTERS, HE_FINAL and LA_EXPANDED. For each, the existing12,000 query occurrences become a synthetic ciphertext optimization population; they are not newly held-out evaluation. The dictionary remains the10,000-token E063 fit vocabulary. No native text or main manuscript holdout was used.


Each view has one frequency-rank start and three fixed random starts. Every start executes5,000 annealing proposals with temperature20 to0.2 matched-token units, retains the first strictly best key, then performs up to25 greedy full-neighborhood steps. The objective is exact dictionary-hit count only. Radix integers encode complete bag multiplicities exactly; incremental swaps use no probabilistic hash. No tuning, extra starts, contextual objective, spelling edit, language competition or success-triggered stopping.

## All search outcomes

Each row scores12,000 occurrences. Symbols correct compares the entire supplied alphabet, not just common letters. Correct words use the same frequency/tie rule as E064 after applying the recovered key.

| View | Start | Correct key symbols | Dictionary hits | Correct words |
|---|---|---:|---:|---:|
| AR_LETTERS | frequency | 37/37 | 6959 | 6522 |
| AR_LETTERS | random 1 | 0/37 | 2973 | 0 |
| AR_LETTERS | random 2 | 4/37 | 2749 | 0 |
| AR_LETTERS | random 3 | 3/37 | 2747 | 0 |
| EN_LETTERS | frequency | 26/26 | 10332 | 10196 |
| EN_LETTERS | random 1 | 0/26 | 4395 | 0 |
| EN_LETTERS | random 2 | 2/26 | 4850 | 159 |
| EN_LETTERS | random 3 | 1/26 | 4423 | 0 |
| HE_FINAL | frequency | 27/27 | 7886 | 6650 |
| HE_FINAL | random 1 | 1/27 | 4569 | 0 |
| HE_FINAL | random 2 | 6/27 | 4574 | 15 |
| HE_FINAL | random 3 | 5/27 | 4788 | 423 |
| LA_EXPANDED | frequency | 23/23 | 7800 | 7571 |
| LA_EXPANDED | random 1 | 23/23 | 7800 | 7571 |
| LA_EXPANDED | random 2 | 2/23 | 2774 | 23 |
| LA_EXPANDED | random 3 | 2/23 | 2504 | 45 |

Exact full-key recovery is5/16 starts: all4 frequency starts and1/12 random starts. All16 runs end at a strict-improvement one-swap local optimum. This does not certify a global optimum or imply that no equal-score plateau route exists. The11 unsuccessful starts have0-6 correct symbols, and their word recoveries range from0 to423/12,000. Full-key recovery still leaves dictionary/OOV and anagram-choice errors established by E063/E064.

The full evaluation table also reports observed-symbol and character-occurrence-weighted correctness, wrong-symbol lists, and correct-key references. Predictions preserve192,000 outputs across16 starts; block scores preserve384 rows. Every proposal, acceptance decision and complete greedy-neighborhood score list remains in the16 compressed search records linked by the manifest.

## What this establishes and what it does not

Observation: with the true language-specific alphabet and dictionary fixed, frequency initialization plus this bounded search recovers hidden bijections in four known-text controls. Observation: random starts frequently reach bad local optima whose dictionary hits greatly exceed their correct-word counts. Inference: initialization and known-language constraints supply useful information; dictionary matching is a usable optimization signal here but cannot independently certify a reading.

Four related, genre-matched text views and fixed seeded runs are a pilot, not an estimated general success probability. These texts were already exposed during framework development. No unseen-language rejection test, altered tokenization, homophonic cipher, noisy glyph channel, missing vowel reconstruction or native manuscript decoding has been demonstrated. The optimizer discards word order and within-word letter order by construction; key recovery cannot establish sentence meaning. A letter-frequency-ranked initialization has substantial prior information that random starts lack.

The original Hauer-Kondrak training corpus/decoder was not reproduced here. This is a separately registered simple dictionary-objective search following functional/proximity audits; it is not a claimed replication of their reported Voynich reading.

## Verification and resources

Fourteen scientific fixtures check radix injectivity, exact swap updates, inverse permutations, weighting, frequency ties, deterministic replay, best-so-far retention, truth-field rejection and tiny-space greedy optima. Independent verification uses translated/sorted character strings instead of production radix codes, reconstructs encryption and requests, replays all proposals and acceptance decisions, verifies every greedy-neighborhood score and final key, and reconstructs all192,000 predictions and384 block metrics. [Validation](../results/E066/v1/validation.json) records exact counts and prior-hash preservation.


## Next step

Close this initial known-answer decoding-readiness pilot without new normalization/search variants. Preserve the positive control and failures for a later manuscript-methods synthesis. Execute the deferred E029 lineage question as [E067](../experiments/E067_design_brief.md), tracing context-triggered prefix proposals through mutations, rejection and final emitted words while requiring byte-identical generator outputs.
