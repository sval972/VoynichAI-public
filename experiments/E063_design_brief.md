# E063 design brief - Known-key word-bag coverage and ambiguity

## Plain-language explanation

Before trying to interpret scrambled Voynich words, test an easier case with known answers. Pretend the letter-substitution key has already been solved. For each scrambled known-language word, ask which words from a fixed training dictionary have exactly the same letters. Count whether the real answer is present, unique, ambiguous or missing. A dictionary match can be wrong even with the correct key: an unseen word can share its letters with a different familiar word.

This is a necessary decoding-readiness check, not a decoder or a language guess. It can show the difference between a high dictionary-hit rate and actual recovery. Context may help choose among valid candidates, but cannot produce an out-of-dictionary target under a strict fixed-vocabulary decoder.

## Scope to preregister before running

Use only the existing E05510,000-token fitting sequences per named view and both E055/E057 frozen500-token query batches. No new source, query selection, native text, mapping search, spelling edits or relaxed emissions. These are previously exposed adaptive controls. Preserve each view independently; witnesses/languages/views/batches are not independent observations. Do not compare literal character bags across different scripts as a language classifier.

A word bag is its exact Unicode-letter multiset under the view's declared normalization. The known bijective key can be treated as already inverted: it cannot change bag compatibility. Build the candidate lexicon solely from distinct fitting word strings, grouping by exact bags and retaining fitting counts. A target is the normalized word in that same named view, not its original vowel-restored/source spelling. In particular, an artificial-abjad view does not measure recovery of deleted vowels; that would require a separately defined target/emission model.

For each query occurrence preserve its ID, exact normalized target, bag, complete sorted candidate list and fitting counts. Partition outcomes into five exhaustive categories: no candidate; unique candidate equal to target; unique candidate different from target; multiple candidates including target; multiple candidates excluding target. Also record target-in-fitting-vocabulary directly. Verify that the recoverable-target count equals exact vocabulary coverage and never exceeds the bag-hit count.

Report per view/batch/book/block counts with original500-token denominators, pooled occurrence counts and equal-block summaries. Do not silently remove unseen words. Aggregate unique-bag/type counts separately from token-weighted results. A lexicon-limited oracle recovery ceiling counts targets present among candidates; unique correct candidates provide unambiguous recoveries, while unique wrong candidates expose misleading dictionary hits. No probability of natural language or semantic coherence follows.

## Predictions and tests to freeze

Expect bag-hit coverage >= true-target coverage by set inclusion; equality or a nonzero gap is an outcome, not assumed. Artificial abjads/final folding may increase ambiguity, but compare complete named-view outcomes without selecting a winning representation. Inputs from different views need not align one-to-one after empty-output deletion; avoid an unregistered paired causal claim.

Scientific fixtures should include stop/pots sharing a bag, a held-out target whose bag matches only a wrong known word, repeated letters, exact target absence, anagram pairs with unequal fitting frequencies, equal-frequency ambiguity, Unicode final forms under declared views and disjoint training/query book roles. Independently reconstruct bags from sorted characters versus count tuples, every lexicon group, exhaustive category sums, oracle identities and all input hashes. Never execute old verifiers that overwrite sealed reports.

No language-score tuning, mapping optimization or sentence interpretation. If moving to a contextual decoder afterward, freeze its vocabulary, unknown-word policy, language model and evaluation target separately; dictionary-hit percentages must remain distinct from correct recovery. Deferred E029 proposal lineage is still an alternative ready mechanism study.

CPU target seconds to a minute, output capped prospectively, all artifacts/caches in VoynichAI; no GPU/Azure. Register exact implementation and limits before execution. This design is unexecuted at the E062 allowance checkpoint.
