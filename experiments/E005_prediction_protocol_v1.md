# E005: folio-separated development prediction and token reuse

Version 1.0. Frozen 2026-09-19 after fold-support inspection, before predictive outcomes. Internal prospective protocol. This is development cross-validation within the previously explored training partition, not untouched main-validation/test evidence.

## Plain-language explanation

We will teach several simple guessing systems using some manuscript pages and ask them to predict characters on other pages. One system only learns common characters; others remember the preceding one or two characters or know how close they are to a space. We will also let them produce imitation text and check whether they reuse apparent words as often as the manuscript does. Better guessing is evidence of structure, not a translation.

## Data and folds

Use all six E003 ZL/IT strict/split/join training views with unchanged exclusions. Fixed physical-folio development assignments are in `data/metadata/E005_development_folds.json`: first 64 SHA-256 bits of `E005-development-fold-v1|folio_group`, modulo five. Recto/verso and all witness versions stay together. All five folds have support; retain uneven sizes. Fit each source/view separately using four folds; score/generate on the fifth. No cross-locus character transitions. Never use the main validation/test text. Support, character/token/locus counts, fitting/evaluation groups and vocabulary hashes must be recorded per fold.

The study conditions on each evaluation token's observed length and locus placement. This information is supplied identically to every model, so this tests character arrangements given external lengths, not prediction of word lengths, word boundaries or natural stopping. Tokens are space-separated transcription units, not established linguistic words.

## Fixed normalized models

Alphabet is the 25 basic-EVA codepoints `abcdefghijklmnopqrstuvxyz`, specified independently of fold contents. Reject any unsupported unit; do not fit an alphabet from evaluation text. START is a context sentinel only, never an emitted symbol. All outputs have positive probability through fixed smoothing.

Five scored models:

- U: pooled character frequencies with additive 0.5 per alphabet symbol.
- P: position-only, where bin is `(is_first_character, min(2, characters_remaining_after_current))`. Six possible bins distinguish start, last and penultimate positions without unrestricted exact lengths.
- M1: preceding single codepoint, using START at token start.
- M2: preceding two codepoints, left-padded with START.
- M1P: preceding codepoint plus the P position bin.

For every conditional context use `(count(context,c) + 20 * backoff_probability(c)) / (context_count + 20)`. P and M1 back off to U; M2 and M1P back off to M1 with the same preceding codepoint. Unseen contexts use the same formula with zero counts, giving exact backoff. No smoothing search, probability flooring, feature selection or minimum-count pruning. Fit every count solely on fitting folds. Record observed context rows, nonzero count cells and the nominal context-count times (25−1) parameter bound including required backoff rows; this is a capacity diagnostic, not an exact effective parameter estimate.

For an externally specified length L, the product of normalized next-character probabilities over L steps is a normalized distribution on all length-L strings. There is no end-of-token emission or claim that this is a naturally stopping process conditioned on its length. Generation must use the same probabilities as scoring; stopping is externally forced at L.

## Predictive endpoints

Save every out-of-fold token's observed-character probabilities, token negative log probability in bits, group/fold/locus/token index and whether the complete token occurs in the fitting vocabulary. Save fitted count tables so complete distributions can be reconstructed. Aggregate bits per observed character both over all characters and as the equal-weight mean of per-folio bits/character. The folio-weighted score is primary; lower is better. Also show all fold-level scores and count coverage.

Five fixed paired contrasts, positive meaning improvement: U−P, U−M1, M1−M2, M1−M1P, M2−M1P. Report per-folio differences and 2,000 fixed-seed whole-folio bootstrap resampling ranges (seed namespace E005-bootstrap-v1). These resample fixed out-of-fold scores without refitting models, so they omit training/model-selection uncertainty and are not population confidence intervals. No p-values or family-wide language/mechanism rejection. Do not treat correlated source views as independent confirmations.

Predictions, motivated by E004b: M1 improves on U; M2 and/or M1P improve on M1; character-score gains need not reproduce token reuse. Negative outcomes must be retained. Comparing position/history complexity via out-of-folio scores does not establish historical causality.

## Generation and lexical control

For each fitting-fold model generate all corresponding evaluation-locus token-length templates, resetting character context at every token. Use three fixed seed labels 20261001, 20261002, 20261003 and SHA-256 namespaces combining the view-content fingerprint, fold, model and seed. Save generated tokens with identifiers, original lengths and per-token novelty against that fold's fitting vocabulary. Pool only after every locus has been generated by a model that excluded its folio group.

Add a construction-only empirical-token sampler: choose uniformly among fitting token occurrences of the required length (thus preserving empirical frequencies within that length). If a length is absent, draw from U and flag the fallback. It cannot give nonzero likelihood to every unseen token, so it is not scored as a character model. It is a lexical-memorization reference, not a proposed historical mechanism. Evaluation tokens may never enter its seed lexicon.

Compare observed and generated source pools using the exact E004b metrics/budgets: local windows at 512/2048 characters, within-token rarefaction at 128/512 occurrences per order, and 256 whole tokens. Use 32 resampling replicates per observed pool/generated realization (less precise ranges than E004b's 128), retaining all 114 pools (6 views × [1 observed + 6 constructions × 3 seeds]). Sampled outputs follow the E004b fixed counting conventions; do not rename the within-token H2−H1 difference as actual paired-context conditional entropy. Additionally report complete-pool novelty fraction and lexicon-fallback counts using the correct fitting-fold vocabulary for each token. No tuning to improve these outcomes.

## Validation, preservation and compute

Tests must cover normalized probabilities for seen/unseen contexts, exact small-alphabet hand calculations, total probability across all short fixed-length strings, START isolation, same probabilities for scoring/sampling, folio separation and fitting-vocabulary isolation, externally specified length preservation, deterministic seeds and no main-holdout input. Check original and E004b hashes before execution. Preserve frozen counts, predictions, generated texts and numerical results in `results/E005/v1/`; compressed artifacts are allowed. Partial runs must remain preserved and cannot be overwritten.

CPU budget: target a few minutes, hard cap ten minutes checked after each source/view; checkpoint each completed view. Estimated artifacts under 100 MB. No GPU/Azure. Notify before execution. If the cap is reached, save partial results and stop before extending it. After all fixed comparisons, write a report including a plain-language explanation, limitations, next decision and provenance. This stage does not authorize opening the main validation/test partition or declaring a decipherment.
