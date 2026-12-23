# E097 - Selected-key conditional order diagnostic, v1

Registered 2026-09-27 after code inspection, before new diagnostic computation. Reuse frozen E079 queries, model states and E078 expanded dictionaries. All text is already exposed; adaptive diagnostic, no fresh corpus/holdout claims. No native data, language search, model tuning or threshold selection.

## Audit gate

Reconstruct E072 occurrence-selected and E076 U type-selected keys from their four saved search outputs using the original score/tie rules. Verify selected output hashes, model and dictionary states, fitting/estimation/query token disjointness, and that key selection predates E079 query opening. E076 requests and E081 certificates establish order-blind estimation search inputs; more directly, the present within-query permutations cannot change any already frozen selection input. Ciphertext is permuted as complete records inside fixed E079 segments; segment membership and book/block labels do not change. Candidate construction must use ciphertext and keys only, never target words. Compare recovered outputs with targets only after scoring. Do not rerun invariant search or imply independent optimizer replication.

## Fixed arms and endpoints

Four views in order AR_LETTERS, EN_LETTERS, HE_FINAL, LA_EXPANDED. Four arms: U (E076 U selected), O (E072 occurrence-selected), ORACLE (true constructed key), ROTATE_U (replace each U output index j by (j+1) modulo alphabet size). All are permutations. The rotation is a deterministic wrong-key stress control, not a model of arbitrary nonlinguistic text. It need not be wrong at every position relative to the true key. Never select among arms using outcomes. Identical keys may have identical results; retain all arms and label redundancy.

Retain E079 book/verse/500-block segments exactly, no new segment cap. Group products and recovery summaries by (book,block): four 500-word groups per view. Use exact rational maximum-context-path probabilities and invariant maximum-unigram products as E091. Report exact-rank numerators out of100, ties conservative, all-tied flags, descriptive log ratios, and every group's true-key symbol accuracy, ciphertext-occurrence-weighted key accuracy, correct/wrong/unknown words and target coverage. Known truth is audit-only; no decoder access.

Two prespecified reference families: ALL permutes all records within a segment; LENGTH permutes only among slots of equal ciphertext length inside each segment. Repetition0 is observed order; repetitions1..99 use random.Random(970000 +10000*view_index +1000*family_index +repetition), one RNG traversing segments in original order. ALL uses rng.shuffle(index_list); LENGTH traverses length bins ascending and shuffles copies of their ascending indices. Same reference orders across all key arms. Persist every order, candidate-only base request, path probability, tie count and per-group product hash. No model-family maximum is taken: each arm is separately prespecified, and reporting best arms post hoc is prohibited. No significance or language/translation probability claim.

Predictions: U and ORACLE are exactly identical where their keys coincide. Type-selected English may preserve strong order evidence despite rare symbol errors. At least one incorrect O key may retain order evidence from partially correct mappings; this would falsify interpreting a favorable order rank as exact key validation. ROTATE_U may lose evidence or become mostly unknown; even a favorable outcome cannot establish general false-input rejection. Length conditioning need not weaken every finite rank. All outcomes retained.

## Verification and operations

Scientific tests cover key validation, rotation, ciphertext-only candidate construction, selection ties, independent permutations and order-invariant unigram products. Run tests before preparation. Freeze code and inputs before evaluation. Independently rebuild models from fitting rows, candidates using count vectors, permutations, full exact paths, all group products/ranks and accuracy counts. Cross-check observed U/ORACLE decoding with sealed E079 actual-order paths. Verify all prior hashes.

Local CPU estimated5-10minutes including verification, storage<200MB. Checkpoint each view/arm/reference-family result and verify completed files on resume; stop at configuration boundary if interrupted. No GPU/Azure or background work after turn. Every report includes plain language; local commit only.
