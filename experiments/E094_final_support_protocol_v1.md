# E094 — Maximum support of exact compatible final symbols, v1

Registered 2026-09-27 before weighted subset optimization or new Hebrew final-form rates. Adaptive training-only consequence of E084; no native holdout access, new units, dictionary decoding, noise exceptions or favorable-view selection. This quantifies the already observed rare compatible sets, rather than reopening E084's closed constraint-tuning lane.

## Mechanism and exact endpoints

Retain E084 assumptions verbatim:22 ordinary+5 distinct final identities; each plaintext word contains at most one occurrence from the final set; forms realized before arbitrary within-word permutation; fixed injective substitution; unchanged word boundaries, symbol units and multiplicities; no folding, homophony, insertion/deletion or error allowance. These are conditional assumptions, not a universal medieval Hebrew claim.

For all32 frozen E030/E084 configurations retain separate witnesses, spacing policies, cohorts and EVA/STA units. Primary presentation remains the four strict witness-matched panels. Reconstruct all token memberships and assert training physical-group split and unit-map roundtrips. Reuse and independently check the E084 graph/alphabet/support.

If N>27, both mechanisms are inventory-infeasible: retain that status and no support percentage. Otherwise enumerate compatible subsets of eligible symbols for every k=0..5. An eligible symbol never repeats within a word, and an allowed pair never co-occurs. MISSING_ALLOWED requires k>=max(0,N-22); OBSERVED_FIVE requires k=5. For each feasible mechanism compute maximum and minimum supported word-occurrence counts, all maximizing subsets, total feasible subset count and counts by cardinality. Min/max are extrema, not a claim that every intermediate integer is attainable. If no subset exists, retain infeasible status, not a zero-support estimate.

For a compatible subsetF, each word has0 or1 total F occurrences, so the number of words with an F symbol is exactly the sum of member occurrence weights. This yields a hard cap under the specified representation/mechanism. Preserve all maximizing ties and the IDs of covered token occurrences, literal spellings, units and physical groups for each maximizing set. Preserve source-group support/word denominators. Never interpret labels as sounds or choose a maximizing set as a decipherment. Bound computation must not access validation/test text.

Enumeration cap100,000 candidate combinations per inventory-feasible configuration; inventory-infeasible STA panels require no weighted search. If the cap is exceeded preserve failure and stop interpretation. Deterministic size-then-lexical ordering; no frequency threshold or pruning that changes the set space.

## Modern Hebrew controls and limits

Audit exactly the existing20,000 E078 fitting_HE_FINAL rows and all2,041 eligible words from the E087 Hebrew introduction. Preserve source token IDs and normalization provenance. Use fixed final characters U+05DA/U+05DD/U+05DF/U+05E3/U+05E5. Record each word's total final count, positions, whether any final is nonterminal, all violations of the at-most-one rule, per-final supports, denominators and per-book/paragraph-group counts. No removal of offending words or new normalization. Recompute no native terminal-position statistic.

Compare these source-specific final-containing-word rates descriptively with native caps. These rates are not a universal minimum for Hebrew, independent language replicates, historical glyph evidence or a calibrated statistical rejection. Do not derive an unconditional exception/noise lower bound by treating a modern control rate as the unknown manuscript truth. If final forms are folded, realized after scrambling, represented by other units, or not injectively mapped, the contract changes and these bounds do not automatically apply.

Predictions: native compatible sets may have very low total support because their members are rare; allowing missing finals may pass abstract capacity while still imposing a small support ceiling. Modern controls may have much higher observed final-form usage, but their exception rates must be audited rather than assumed. Retain contrary results and all representation dependencies.

## Verification and reporting

Scientific fixtures cover repeated-symbol exclusion, pair conflicts, weighted versus cardinality maxima, capacity, zero/absent finals, ties, within-word permutation and exhaustive small-word examples. Independent verifier reconstructs eligible sets directly from literal word counters and tests every subset word by word, verifies extrema and every support witness without relying solely on graph weights, audits control Unicode positions separately, and checks prior seals. CPU target under3minutes, hard10minutes; storage<50MB, checkpoints by configuration. No GPU/Azure. Plain-language report, state update and local commit. Close further tuning absent new historical/representation evidence.
