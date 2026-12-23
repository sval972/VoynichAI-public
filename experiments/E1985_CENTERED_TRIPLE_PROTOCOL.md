# E1985 - A centered three-line test of isolated word pairs

## Question

An individual word can belong to at most one non-independent
pair in the coherent E1984 law. Any triple then includes a word
independent of the other two, conditional on the supplied word
probabilities and chosen layout. A centered three-word product
must average to zero even if pair strengths and placements are
arbitrary. A shared page preference can instead make the product
positive. Test this distinction on the full hidden-width cohort.

E1764 compares raw pair and triple rates on aligned cells.
E1768 bounds four-line rates given raw pair/triple constraints.
E1797 centers two edit indicators sharing an observed word.
E1755 predicts two-way exact rates from a shared word. The
statistic here centers each of the three word occurrences on
its own supplied probability. The isolated-pair restriction
is independent of placement, word roles and edit kernels.

## Input and information

One exact producer and auditor pass on E008 strict derived TRAIN,
SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Literal history UNKNOWN_IN_INDEX_COVERAGE. Manually reconcile
E008, E1755, E1764, E1768, E1797, E1971, E1972 and E1984.
Leave their exact scopes closed. No archived result payload,
raw data, historical, protected, image or outside source.

Use E1972's full familiar held parity frame and E1971's
BOTH_LOCAL law separately for each witness. The off-fold
vocabulary and fitting/held geometry are unchanged. Each
occurrence receives its indexed role, familiar status and
the observed opposite-parity donors. Do not supply target
spelling or width to its marginal. Deterministically pack
each marginal onto 10^12 units by flooring and then giving
the remaining units to the largest remainders, with the
literal word as the tie-break. The total is exact. Per-word
difference from the original q is at most one unit.

## Matched pair and triple observables

For slot i and candidate word w, write X_i(w)=1[word_i=w]-q_i(w)
using the packed marginal. For each triple of slots from
three distinct lines in the same held part, measure
sum_w X_1(w)X_2(w)X_3(w). The paired measure on those exact
opportunities is the mean of the three sum_w X_i(w)X_j(w)
products. Compute the exact centered sums with elementary
symmetric polynomials over per-line sums. The auditor uses
incremental exact sums. Retain triple, raw equal-three,
and projected equal-pair counts. All targets belong to the
same finite vocabulary; zero probability entries remain.

An arbitrary layout-chosen mixture over independent blocks
of size one or two has zero triple product, provided every
block preserves the specified individual marginals for each
layout. It may have positive centered pair moment. Define
the alternative from the pointwise minimum across eligible
role marginals in a part. Its mass is b and its normalized
word law is R. Draw one anchor A from R. Independently at
each slot choose A with chance rho, and otherwise emit
from (q_i-rho*R)/(1-rho). Interpret rho=1 only when all
residual masses vanish. Restrict rho to the minimum b of all
triple-eligible parts sharing that activation.

This anchor preserves each marginal and predicts centered
pair and triple rates respectively rho^2*(1-sum R^2) and
rho^3*(1-3*sum R^2+2*sum R^3). The latter coefficient is
six times the sum of distinct-support probability products
on R. It is positive for at least three supported words.
Report both fitted rate constraints rather than accepting
a positive triple moment alone as proof of this anchor.

## Frozen decisions

Require 2,000 distinct-line triple opportunities across 25
physical groups per witness. Part and group dispositions,
including parts with no triples, remain in the ledger.
Carry pair-only and total familiar geometry to published
E1972 anchor counts. Equal group weights apply to means
and all single-group deletions. Use 2,000 fixed group
resamples, seeds 1985000 and 1985100 for the triple and
plus 1 for the matched pair.

A robust centered triple exceeds +.00025 at the point and
all deletions with the lower group range above zero, or
the symmetric negative rule, in both witnesses. Zero is the
isolated-block restriction. Equivalence needs the means,
deletions and ranges inside ±.00025. This uses the .00025
higher-order tolerance of E1768. Compare small numerical
envelopes separately. Changing a product of order k by
packing the original q shifts its rate by at most k*V/10^12,
where V is the maximum eligible vocabulary size for the view.

For the anchor, require the two moments within .001 for
the matched pair and .00025 for the triple. Bracket each
role-pooled coefficient outward at 10^12 units. Project
the two nonnegative bounds in a common exact variable
z=rho^6 by cubing the bounds on rho^2 and squaring the
bounds on rho^3. Use tightened bounds for an inner
certificate. Report each full witness and a common
activation, with all deletions. Positive or negative
triple claims and anchor capacity are distinct. A
certificate fits conditional TRAIN moments. A miss can
also reflect incorrect one-word probabilities. No
chronological, physical, semantic or language inference.

Qualify finite exact enumerations, independent pair and triple
sums, coherent isolated-block and shared-anchor fixtures,
and both full invented phases. Source-free frozen dispatch.
Expected under two minutes per local phase, cap 300 seconds,
512 MiB, 4 MiB result and 1 MiB progress. Checkpoint each
group. Preserve started-phase failures and retire unused
passes. No native retry or backfill.
