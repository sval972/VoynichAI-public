# E064 design - Known-key contextual word selection

## Plain-language explanation

When a scrambled word can be several dictionary words, neighboring words may reveal which is intended. Compare a frequency-only choice with a simple model of adjacent words while giving both the same correct letter key and fixed dictionary. Count actual correct words, including all the cases neither method can solve because the true word is absent.

## Proposed frozen study

Use E063 candidate lattices and the same E055 fit tokens. Fit word-unigram and smoothed word-bigram models using fitting text only. Reset at each book/verse boundary using preserved IDs; never create a transition across books, verses or a query block edge. Query targets are for scoring only, not model input. Decode exact bags jointly within each bounded query segment using dynamic programming. Unknown output is a reserved sentinel only when a bag has no candidate; never secretly add an absent target, copy its spelling or remove it from the denominator.

Freeze smoothing, unknown policy, deterministic tie rules, boundary behavior, inference objective and resource limits before outputs. No hyperparameter selection or language comparison. Report fixed unigram, bigram, E063 oracle ceiling, gains/losses and errors split by the five E063 categories, with per-block/book/batch/view metrics and original denominators. Unique candidates cannot change between decoders; changes must be within ambiguous bags. State that this normalized target does not restore abjad vowels.

Verify probabilities and Viterbi on hand examples / exhaustive tiny paths; independently reconstruct fit counts, candidate restrictions and all prediction scores/accuracy with a separate high-precision dynamic program. Preserve no-key, unknown-vocabulary and modern-text limitations. A gain is evidence of usable context in known text, not Voynich decipherment. If vocabulary ceilings dominate, defer mapping search until a clear generative unknown policy exists; do not endlessly tune the same eight views.

Expected CPU seconds to a few minutes, modest output, no GPU/Azure. This is design only; preregister exact details before executing.
