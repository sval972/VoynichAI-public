# E1206 — Do the fitted laws generate enough adjacent equal words?

Cycle 28 block 1. Registered before implementation and new input reads.

E1205 showed a spelling advantage without supplied spaces or counts. That
score does not establish generative adequacy. Test exact adjacent repeats
within line tails. E1126, E1132 and E1143 tested cross-line exact recurrence
with other spelling models. E1173 compared repeated pairs between lines given
observed composition. None asks this one-line repeat question for these laws.
Select this check over another annotation-removal or count-fit variant.

Use only the exact E1165 TRAIN frames and each phase's corresponding E1193,
E1198 and E1205 numeric outputs. One pass per applicable file and phase.
Frame hash history lookup missed the index. Manual review establishes all
named prior identities and closed passes. Same E1182 grouped units, physical
folds, whole-line eligibility and f2/f7 exclusions. Supply the last glyph of
the observed first word and the original number of eligible line opportunities.
Do not supply tail words or counts for the primary prediction. No refit,
external fitted stock, historical input, protected data, raw or images.

## Exact prediction

Use AGE_SEP and POOLED_FULL as frozen in E1205, including the common stop and
word-age cap and off-fold count means. Let P_b(w) be the probability of a
complete tail word given prior final glyph b. Compute the 23 by 23 stochastic
word-end transition T(b,c) by summing words with last glyph c. Compute
`R(b) = sum_w P_b(w) P_last(w)(w)` for the next two complete words to be equal.
After their first glyph the two paths have the same address. Summing squared
transition factors over shared continuations gives the suffix kernel, with
the final glyph matched to the initial state of the second word. Audit by
propagating forwards from a fixed first glyph, separate from the backwards
suffix calculation. Verify T normalization and all probabilities.

For count K, expected adjacent equal pairs in the tail are the appropriate
entry of `sum_{j=0}^{K-2} T^j R`. K−2 follows the marginal negative-binomial
distribution of the E1205 shared Gamma-Poisson count law. With `p=2/(2+mu)`
and `q=1-p`, its survival at j is `q^j (1+j*p)`. Evaluate the infinite sum
by two linear solves with `I-q*T`. Audit with direct positive summation and
an explicit omitted-tail bound. Sharing the count rate affects covariance
among lines, while the expected count uses its marginal law. Preserve the
count-given expectation and observed/expected pair opportunities as fixed
diagnostics. No simulated text or actual count in the primary expectation.

## Endpoint and scope

Compare observed minus expected adjacent equal pairs per eligible line, then
average physical groups equally. Both overlapping pair opportunities count.
Adjacent pairs involving the supplied first word are excluded. Score both
models and preserve the signed difference. Primary AGE_SEP underprediction
requires mean residual >.01 per line and positive lower paired bound in both
witnesses. Overprediction uses the symmetric rule. Within margin requires
both ranges inside [−.01,.01]. Otherwise unresolved. Use 2,000 paired group
draws, seeds 1206000 plus view index. This checks the mean, not the full
distribution of repetition, and uses adaptive TRAIN groups. No new variants.

Qualify finite enumeration on an invented alphabet, transition and repeat
normalization, count expectation and count-given controls. Audit every event
identity against the sealed E1205 rows, all kernels and group resamples.
Forecast under two minutes per phase and 16 MiB output. Hard caps 600 s and
128 MiB. Preserve partials and close consumed or retired passes without retries.
