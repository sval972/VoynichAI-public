# E057 - Fixed complementary rank-frequency control pilot

Prospective adaptive follow-up to E056, before new query selection/features/outcomes. E056's failures remain immutable. No native text or new source. Inputs: E055 token layers for LEV/NUM/DEU, E055 selected fitting blocks, E056 protocol/code/score seal. Main corpus holdouts remain inaccessible.

## Cohort and support

GEN/EXO fitting stays exactly E055's10,000 tokens per view. For each of eight views and three later books, take eligible nonempty token positions2000..3999 (zero-based, end-exclusive), divided into four500-token blocks indexed4,5,6,7. Require>=4000 available; fail without replacement if short. Prove token-ID disjointness against E056's positions0..1999 within each view/book. This reuses the same book roles and related translations after adaptive feature design: new blocks are unscored, not independent book-level confirmation. Save exact selected IDs/words and layer hashes.

Use exactly E056's PRIMARY, FINAL_FOLDED, ABJAD, LITERAL panels, one declared acquisition view per language. No best-panel selection. Query labels remain unavailable to distance/inference routines.

## Three frozen feature families

PARTITION: unchanged E056 empirical partition distributions, exact lengths2..6, equal-length-weight mean total variation. Query>=5 and candidate>=50 tokens at every length.

FREQUENCY: concatenate all selected whole words; count each Unicode letter and sort its empirical frequency in descending order. Compare sorted vectors padded by zeros to their common maximum dimension; distance is half the sum of absolute differences. No symbol-identity alignment, smoothing, equal-alphabet truncation, stopword removal or fitted parameter. Query must have exactly500 nonempty letter words and positive character count; candidate exactly10,000. Does not require PARTITION length floors. Save ranked integer counts and character totals, not a language-dependent character mapping.

COMBINED (primary new model): exact arithmetic mean of PARTITION and FREQUENCY distances; requires both supports. Fixed1/2 weights, no optimization. PARTITION and FREQUENCY are diagnostic ablations, not alternative winners. Three families times four panels reported completely.

Sorted letter frequencies are invariant to any bijection of symbol labels and arbitrary within-word permutations; verify reversal, sorting and private-use bijection for all104 candidate/query feature sets. They may encode alphabet size, editorial orthography and common-word composition; do not infer a language-independent mechanism from success.

## Calibration, evaluation and reports

Reuse E056's exact tie/abstention and strict gate: all16 LEV calibration queries scorable and uniquely correct; strict max-known-nearest < min-absent-nearest; threshold their midpoint, otherwise unavailable. Evaluate once on32 NUM/DEU queries per configuration. Full gate needs all32 accepted correct and0 absent-language false accepts. No relaxed threshold, extra candidate, feature weight, alternate normalization or query replacement after results. Unavailable thresholds reject all and cannot be advertised as successful rejection.

For fair ablations, report a secondary shared-support comparison on queries scorable for all three families within each panel and role. This is a prespecified diagnostic, not a new acceptance threshold. Report coverage, correct ranks, accepted outcomes, confusion and by-language/book counts. Do not treat blocks/views as independent samples or claim posterior probabilities. This original control is not a Hauer-Kondrak numerical reproduction.

Predictions: FREQUENCY may complement PARTITION because it retains corpus-wide reuse discarded by word partitions. No guaranteed gain or passing gate predicted. Invariance must be exact. If strict gates fail, close this simple fingerprint branch and review more discriminating evidence; do not continue normalizations until a desired language wins.

## Verification and operational scope

Test hand-computed ranked counts, variable alphabets, zero-padding, exact half-distance, relabeling/order invariance, combined averaging, query-size rejection and preserved PARTITION support. Independently reconstruct selection from E055 token layers, frequency counts using a separate counting implementation, all partition features, distances, thresholds and shared-support decisions. Verify all prior hashes. CPU expected under2minutes,<=25MB; checkpoint artifacts; no GPU/Azure.
