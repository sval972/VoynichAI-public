_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1968 - Continuous common sharing strength at fixed word probabilities

## Question

E1967 shares familiar word probabilities across lines. This reduces
the exact-repeat shortage, but the increment is concentrated among
donor-absent spellings. Can a single scaling factor on its sharing
strength match both original repeat targets? This distinguishes
a shortage correctable by overall strength from one needing a
different allocation of dependence. It is an analytic extension
of known TRAIN results, with no claim of fresh confirmation.

## Exact source

Only the archived E1967 authored result
`results/E1967/producer.json.gz`, SHA256
`6102491bd277fa287e8d9b2cbdac1e324c9e0a499919e2540c55ae466c2c3f39`.
The literal history returned UNKNOWN_IN_INDEX_COVERAGE.
Manually reconcile E1967's frozen execution and exact audit,
which bind this archive to its declared prediction and rate scope.
Allow one new aggregate producer and one aggregate auditor pass.
The old E1967 producer and auditor corpus passes remain closed.
Do not open native derived TRAIN, raw transcription, images,
Use only each page part's witness, physical group, opportunity
count, observed total and donor-absent repeats, and its independent
and page-shared expected counts.

## Frozen interval

Keep E1967's probabilities for every word slot. Multiply its
added cross-line covariance for each width and role by one common
nonnegative lambda. Thus each equal-group rate residual has form
B minus lambda times S, with B the original independent residual
and S the one-unit shared-law increase. For lambda between 0 and
21 this has a Dirichlet realization at each cell by transforming
its total parameter theta into (theta+1)/lambda−1, using limits
where needed. The original theta is at least 20. For exclusion,
allow all nonnegative lambda algebraically, even outside the
certified realization range. No other marginal or structural
change is allowed. This multiplier does not fit a language.

Saved moments were held-part counts or exact-input floats
rounded to ten decimals. Bound each stored expected count error
by 10⁻⁸ before estimating slopes. This covers binary conversion
and decimal persistence for parts with at most ten million pair
opportunities. Parse stored decimals as exact rational numbers.
For each nonzero equal-group slope the two outward constraints are

- `B-e_B-lambda(S+e_S) <= 1`.
- `B+e_B-lambda(S-e_S) >= -1`.

The slope error is twice the baseline error bound for a
difference of two stored values. Inward intervals reverse both
errors and intersect with [0,21]. Retain exact and decimal
endpoints for total and donor-absent comparisons.

Apply to each full witness and each single physical-group
deletion, reinstituting equal group weights. If all enlarged
intersections are empty in both full witnesses and every
deletion, report BOTH_EXCLUDED. If the full joint two-view
enlarged intersection is empty but some deletion is open,
report FULL_JOINT_EXCLUDED. Otherwise report OPEN. The
±1-per-thousand practical tolerance is the E1967 criterion.
Group-deletion stability measures influence. This deterministic
calculation does not introduce a new confirmation interval
or decide full likelihoods at other concentrations.

## Qualification and limits

Check independent inequality algebra and fractional intersections,
then two complete invented paths. Cap phase at 120 seconds, 512
MiB peak, 4 MiB payload and result. Checkpoint by witness.
Preserve original partials, retire unused passes after a failure,
and do not retry. A supported exclusion would rule out a common
adjustment of these covariance terms only. A different sharing
pattern or a new marginal may remain viable.
