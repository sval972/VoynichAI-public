_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E066 - Bounded synthetic unknown-key recovery, v1

Frozen 2026-09-24 before encryption/search outcomes. Four PRIMARY views in fixed order AR_LETTERS, EN_LETTERS, HE_FINAL, LA_EXPANDED. No selection from E065 winners.

## Question, population and separation

Can a bounded search recover a fixed substitution key from pooled anagram bags of known text using only exact fit-dictionary hit count? Use E063 fit lexicons and all12,000 query occurrences/view. These previously exposed queries now form the optimization population, not a held-out evaluation. True keys and normalized words are evaluation data only. No native text, new sources, main holdouts, unknown-language competition, context objective, vocabulary expansion or spelling edits.


## Collision-free representation and objective

Base B = max(fit and observed cipher word lengths)+1, so every character count is <B. Plaintext bag integer is sum(count_j * B^j). This injectively encodes full multiplicities at fixed alphabet size. Dictionary = these codes with complete fit candidates/counts. Objective = sum of cipher-bag occurrence weights whose proposed decoded code exists in dictionary; no smoothing or reward for unknowns. Key is a permutation cipher-index -> plaintext-index. Exchanging assignments i,j changes each code by (count_i-count_j)*(B^key[j]-B^key[i]). Verify this exact update; do not use probabilistic hashes.

## Frozen search


Each start runs exactly5000 annealing proposals. Draw two distinct cipher indices using random.sample, sort pair. Temperature at t=0..4999 is20*(0.2/20)^(t/4999), measured in matched token counts. Accept every nonnegative objective delta; for negative delta draw one uniform number and accept iff u < exp(delta/T). Retain the first strictly highest-scoring key seen (no truth-dependent tie choice). After annealing, restore that best key and perform up to25 greedy steps: evaluate every unordered cipher-index pair; choose the highest strictly positive delta, ties by lexicographically smallest pair; stop if none positive. No plateau moves in greedy phase. Save every annealing proposal and accepted/rejected result, each complete greedy neighborhood score list, keys/scores at start, annealing best, and final. Ties and local optima remain outcomes, not failures to be silently rerun.

## Metrics and interpretation

For every start: initial/final hits, exact all-symbol and observed-symbol key accuracy, character-occurrence-weighted key accuracy, number of wrong symbols, normalized-word frequency-decoder recovery with E064 tie rule, correct-key dictionary/recovery references and whether exact key recovered. A final key can match/differ from the reference objective independently of symbol accuracy. Save per-occurrence predictions and per-block recovery. Report all16 starts; do not promote a selected best run without showing failures. Ranking success does not establish search recovery; a recovered synthetic key is not a native language identification or translation. Global optimality is not certified even if greedy neighborhood has no improvement.

## Tests, verification and resources

Scientific tests include radix injectivity by exhaustive tiny bags, integer swap/direct encoding equality, inverse permutation, weight conservation, frequency-start ties, no-unknown-target insertion, best-so-far retention, exact objective ties and greedy optimum on tiny permutation spaces. Independently decode final outputs with sorted plaintext strings, verify all final scores/recoveries and every accepted trajectory state; deterministic replay and all proposal/greedy deltas checked using independent code where practical. Audit request fields and input/source hashes for no truth dependency. Report verification scope exactly rather than claiming exhaustive search certification.

