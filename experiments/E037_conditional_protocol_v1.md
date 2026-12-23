# E037 v1 — Exact fixed-margin reference within base and physical folio

2026-09-21. Freeze before conditional-reference excess/tail computation, after E031 cell tables and E030/E032/E036 effects have been inspected. Adaptive descriptive calibration, not an independent hypothesis significance test. No models fitted, no main holdout use.

## Question and fixed scope

Can a reference that preserves each base's ending counts and position counts on each physical folio recreate the observed number of line-final m tokens? Use the four E032 cohorts, ALL_EVA/STA_STANDALONE masks and E031 eligible r/m candidates. Primary scope BASE_FOLIO; sensitivity BASE_FOLIO_PARAGRAPH. Sixteen configurations. Retain every occupied group, deterministic or variable. Reuse memberships, original source strings and paragraph marked/unknown distinction. Preserve E031 readiness gates unchanged; failed sensitivities stay failed.

## Exact reference and statistics

For a group: n total tokens; l last-position slots; m m-endings; x observed last-m. Under uniform reassignment of m labels to the n slots with fixed margins, weight(x)=choose(l,x)*choose(n-l,m-x), denominator choose(n,m), max(0,m-(n-l))<=x<=min(l,m). Independent reassignment across strata defines a restricted joint reference. It does not assert actual writing has independent/exchangeable tokens.

Convolve integer weight polynomials across all occupied strata. Preserve common denominator, support offset and every integer mass as strings. Save exact rational expectation sum(l*m/n), observed total last-m, excess observed-expectation, and upper-tail mass P_reference(X>=observed). Save each group's distribution and excess, variable occurrences, folio/base concentration and original E031 readiness. Deterministic groups remain in totals, contribute zero excess and do not supply variable evidence. Empty product distribution is a unit mass at zero.

Compute every physical folio's own observed/expected/excess and the full reference after removing each single physical folio; preserve all leave-one-out results, including removal of deterministic-only folios. No cherry-picked exclusions, resampling seeds, asymptotic approximations or p-value threshold.

Descriptive direction criterion: positive BASE_FOLIO excess in both strict ALL_EVA witnesses and positive remaining excess after every single-folio removal. Report separate components, all unit/spacing/paragraph sensitivities, tail masses and support/concentration. Tail mass is a discrepancy under this restricted reference, not probability the manuscript is random, a causal attribution, or a corrected discovery p-value. No confidence/decipherment percentage or odds-ratio model added. Data and pair were adaptively selected; no independent significance claim regardless of tiny tails.

## Verification and stop

Tests: exhaustive label assignments for small margins; joint convolution versus exhaustive Cartesian product; deterministic/empty groups; incompatible margin rejection; independent folio deletion; exact expectation consistency and label symmetry. Independently reconstruct contingency tables from E030 source records, frozen membership and compatible-unit rules; compare E031 tables. Verify reference using a sequential slot-assignment recurrence and rational convolution rather than the production choose-product arithmetic, including all leave-one-out results. Verify all prior seals; preserve failures. Report plain-language interpretation. Expected short CPU work, no GPU/Azure/new sources. Do not extend model or conditioning family after seeing results.
