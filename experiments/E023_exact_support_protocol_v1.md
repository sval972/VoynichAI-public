# E023 protocol v1: exact finite-population similarity expectations

Frozen 2026-09-19 before exact category calculations. E022's design and outcomes are known; this is an explicitly adaptive support/precision follow-up, not an independent replication.

## Plain-language explanation

E022's conservative rearrangements can change some word spellings without changing whether neighboring words count as similar. Calculate exactly which scores can change and what their average should be under the existing rules. This makes the limits of the earlier test measurable without inventing another reference.

## Fixed input and scope

Use all twelve native E022 canonical v2 prepared record sets and both saved FOLIO/LOCUS cell lists. No new source, source selection, representation, role, scope, shuffle, fitting or holdout use. Check E022 and older seals plus preserved failed v1. Retain identical IT variants explicitly. Reconstruct only original within-locus adjacent pairs.

## Exact per-pair law

For adjacent positions a and b, let donor cells A and B contain occurrence multiplicities n_A(u), n_B(v), sizes N_A,N_B. If cells differ, ordered donor occurrence pairs have weight n_A(u)*n_B(v), denominator N_A*N_B. If cells are the same, use n_A(u)*(n_A(v)-1[u=v]), denominator N_A*(N_A-1). The same-cell case is sampling distinct occurrences without replacement, not necessarily distinct word forms. It cannot occur for a cell of size one. Immutable cells produce point masses even though E022 did not consume permutation RNG for them.

Classify every form pair by distance 0, distance exactly1, or distance >1 over the original atomic unit arrays. Sum nonnegative integer weights. Store exact unreduced category numerators with their occurrence-pair denominator; they sum to that denominator. Near numerator = zero + one. For each adjacent pair store donor-cell IDs, group, recipient positions, observed category and probabilities. Cache ordered cell-pair distributions without changing recipient rows. No training-text export beyond already stored E022 material is needed; public outputs contain indices, integers and summaries.

## Exact aggregation and support

For each folio and endpoint (equal, one, near), sum exact Fraction probabilities and divide by its original pair count. Equal-folio primary averages those fractions over the same E022 folios; pair-weighted secondary pools counts. Store reduced numerator/denominator and float projections. Exact residual = observed rate minus exact expected rate. Every sum preserves near = equal + one.

A pair is metric-mutable for an endpoint iff its numerator is strictly between zero and denominator. Save metric-mutable counts and fractions, constant-zero and constant-one counts, and observed endpoint positives among mutable/immutable pairs. Verify metric-mutable support is no larger than E022 identity-affected support. No new support threshold or hypothesis test. Pooled and equal-folio lower/upper marginal envelopes use constant-one and constant-one-plus-mutable counts; they are not jointly attainable corpus extrema or confidence intervals because adjacent recipient pairs share donors.

Compare exact means/residuals with E022's saved 199-reference means and their Monte Carlo SE. Save signed difference and difference/MCSE when MCSE >0. These are diagnostics, not new p-values or reasons to reject runs at an arbitrary z threshold. Marginal expectations alone do not determine covariance, effective sample size, test power, global null variance or semantic content.

## Verification and stopping

Tests compare the law against exhaustive permutations of small occurrence lists, including repeated forms, same-cell and distinct-cell pairs, immutable cells and multi-character atomic units. Verify exact identities and endpoint support decomposition. An independent implementation reconstructs every cell-frequency distribution and per-pair law with full dynamic-programming distances, regenerates rational group/aggregate means and compares observed counts to E022. No producer expectation function is reused by the verifier.

If any conservation/hash/arithmetic check fails, preserve outputs and fix a new version. No adaptive widening or fresh reference sampling. Expected runtime seconds to a few CPU minutes plus verification, modest metadata storage, no GPU/Azure/packages. Finish accessible report and useful support figure, seal, update state and local commit before deciding whether enough allowance remains for another full study.
