# E091 design brief — Constrained contextual order evidence

Dictionary-match scores have exact word-order collisions (E081). E088–E090 show that recovery and context effects also depend on source, vocabulary and passage position. Keep the three current models fixed; stop optimizing fitting selections on these results.

Register a truth-free order statistic using the existing exact candidate-constrained contextual decoder. Compare the best contextual path probability with the order-invariant best unigram product, normalized by query length. Evaluate natural order against a fixed, sufficiently sized set of within-segment record permutations, preserving bags/candidates/lengths. Preserve ties and all-UNK cases, source-group denominators and exact arithmetic wherever possible. Ground-truth correctness is a separate diagnostic, never an input to the score.

Use existing exposed modern groups for this exploratory score audit; do not call it an independent confirmation or a native-language acceptance test. Quantify how often natural order exceeds matched references and where it fails. A conditional order-permutation rank does not establish rejection of all nonsense, and subsequent model/language search would require multiplicity controls. Freeze everything before scoring; no native data or new model parameters.
