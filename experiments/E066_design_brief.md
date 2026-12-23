# E066 design - Bounded unknown-key recovery control

## Plain-language explanation

The correct key scores better than every small mistake when enough known text is pooled. But this does not tell us how to find it. Encrypt known-language word bags with a fixed secret substitution, start searches without supplying that key, and see whether a small, reproducible search budget recovers it. This tests a real missing step between useful statistics and decoding.

## Freeze before execution

Use only the four PRIMARY views (Arabic AR_LETTERS, English EN_LETTERS, Hebrew HE_FINAL, Latin LA_EXPANDED) selected previously in E056, not chosen by E065 outcomes. Pool the same12,000 exposed query words per view; dictionary remains E063 fit-only. These queries now serve as a synthetic ciphertext optimization population, not new held-out evaluation. Randomly relabel the fit alphabet with a reproducible bijection into private-use symbols. Pass only encrypted bags, weights, known plaintext alphabet and fit lexicon to the optimizer; keep truth keys/targets separate for scoring afterward.

Register deterministic frequency-rank start plus fixed random starts, exact objective, annealing proposal count/temperature, best-so-far rule, greedy polishing, tie behavior and hard process/storage/time limits. No target-dependent restarts, early success-dependent budget, weight changes, dictionary expansion or language competition. Score key correctness on all alphabet symbols and on actually observed symbols; report dictionary hits, exact word recovery and correct-key reference. Count all failures and plateaus. Local search cannot certify a global optimum; recovering control keys would not identify a native language or justify testing main holdouts.

An efficient exact bag encoding can use positional integers with a base strictly greater than maximum word length; its collision-free property and incremental swap deltas need independent scientific tests before execution. Verify recovered scores by direct sorted-character decoding, verify every accepted move and deterministic replay as practical, and audit optimizer inputs for no truth dependency. Estimate CPU duration and notify user before a multi-minute run. Checkpoint each start, all inside VoynichAI. No GPU/Azure expected.
