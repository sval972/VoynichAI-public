# E023 design brief: exact conditional expectation and category support

Prepared after E022's completed numerical result. Freeze exact calculations before execution; do not change E022 or refit its reference.

## Plain-language explanation

A shuffled word can change spelling while leaving a similarity score unchanged. E022 counted pairs whose word identity could change, so its support check is only an upper bound on what the test can detect. Calculate exactly which pairs can change each score, and the exact average expected under the same rearrangements. No new scrambling rule or model is needed.

Use every existing E022 native configuration and both frozen scopes. For each observed adjacent recipient pair, derive exact category probabilities from its donor cells. Distinct cells draw independently; positions in the same cell draw two distinct donor occurrences without replacement. Keep duplicate words with their occurrence multiplicities. Enumerate attainable distance-zero, distance-one and farther categories; each endpoint's support is variable only if its exact probability lies strictly between zero and one.

Retain all per-pair integer numerators/denominators, exact equality/one/near decomposition, observed categories and group membership. Aggregate exact mean rates using original E022 pair and equal-folio weights. Compare with saved Monte Carlo means and MC SE only as simulation diagnostics; do not call a per-pair attainable envelope a simultaneously attainable whole-corpus range. Correlation between adjacent pairs remains, so marginal expectations alone do not supply variance, power or confidence intervals.

Use exhaustive tiny donor-permutation fixtures (including same-cell duplicates) and an independent reconstruction, not another parameter search. Report metric-mutable support alongside the earlier identity-mutable upper bound and category-constant contributions to observed totals. Interpret a small residual with sparse score-changing support cautiously. This is a bounded precision/support follow-up to E022, not a new source comparison, translation, language test or holdout confirmation.
