# E2000 — Held length contrasts under a common width shift

## Decision

If the same mean-zero shift to a word-length distribution affects
every recorded line role, the covariance between two roles is
nonnegative along any fixed contrast of those lengths. For example,
E1999 tested odd versus even lengths and found the direction open.
A state with opposing shifts by role can violate the broader
condition. Learn one length contrast on other physical groups
and keep it fixed for the held groups. This tests a stronger
condition without trying alternative length cutoffs on held pages.

E1796 tested a related signed condition using six spelling features
in same-role aligned cells. Here the roles differ, the features
describe complete width categories, and the assigned probabilities
use the E1971 width model. E1997's two-variant restriction and
E1998's line-separation comparison leave the broader state open.

## Source and retained frame

One new producer and one auditor on E008 strict derived TRAIN,
SHA256 `b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Literal history UNKNOWN_IN_INDEX_COVERAGE, manually reconciled
with E008, E1796, E1971, E1972, E1987 and E1999. Earlier
exact passes stay closed. No raw, protected, historical, outside,
image or older result payload. Keep ZL and IT separate.

Use the E1972 original distinct-line, distinct-role familiar slot
frame. Shape counts must match 183 page rows, 252 held parities,
3,732/11,104 familiar slots and 30,633/220,169 cross-role pair
opportunities. Both models use E1971 LOCAL widths, which was
better at held width prediction in E1999. Supply original role,
familiar status and familiar donor widths from other-parity
lines. Actual target widths are scored outcomes. The 13 categories
are widths 1 through 12 and a final category pooling widths 13
and higher. Merge model probability in that category. Pack each
role law into a positive total of 10^12 units by largest remainder.

## Exact signed matrix and held learning

For a target width category x at role r write e_x for its
one-hot vector and z_x=e_x−q_r for the fixed centered vector.
For a pair form the symmetric outer product
(z_x z_y^T + z_y z_x^T)/2. Under any role-common mean-zero
conditional shift, its expectation is E[Delta Delta^T],
regardless of the reference role-specific probabilities.
The quadratic product is nonnegative for every fixed direction.
A valid case with two opposing role shifts gives the reverse
sign along their changed widths. This is a conditional property
of the assigned marginals and conditional independence.

For each outer test fold use only other physical folds for
direction fitting. Every calibration observation uses a width
fit that excludes both the outer fold and the calibration
observation's own fold. The held fold uses the usual width
fit excluding itself, with exact original cohort. Aggregate
integer matrices and pair counts before dividing within group,
then average groups equally, then average the two witnesses.

Choose the eigenvector of smallest eigenvalue on the constant-
free unit Euclidean subspace via a fixed orthonormal Helmert
basis. Fix sign using the largest absolute coefficient and
quantize to 10^8 integer units with exact zero sum (last
coordinate balances exact rounding). Use the exact integer
direction divided by its Euclidean norm in evaluation. Test
that direction alone on each held group, without score
adaptation. The auditor independently aggregates line pairs,
checks the eigendirection via shifted SVD and uses the same
canonical quantized eigenvector for exact reconstruction.

Each training fold needs 15 calibration groups and 5,000
cross-role pairs per witness. Require 10^-5 smallest-eigenvalue
separation for all five directions before a joint verdict.
Coverage and fits stay visible even if support fails. The
held frame requires 25 groups and 5,000 pairs in each witness.
Average held normalized products by group, then use 2,000
group draws and every one-group deletion. Require a negative
point and deletion beyond .2 covariance units per thousand
pair opportunities and a negative upper group endpoint in
both witnesses to exclude the common-state implication.
Other directions, representation choices and q accuracy
remain open when the tested constraint passes or is uncertain.

## Qualification and limits

Use direct known-answer toy counts, a valid opposed-role
width state, held geometry without target leakage, sign and
constant-direction invariance, independent matrix and eigen
checks, and full source-free nested synthetic phases.
No huge rational strings after summing. Serial local maximum
600 s and 512 MiB each, 4 MiB uncompressed output with fold
and group checkpoints. Preserve failure and retire unopened
passes with no backfill. Verify with new outputs and receipts.
No language, semantic or historical state is inferred.
