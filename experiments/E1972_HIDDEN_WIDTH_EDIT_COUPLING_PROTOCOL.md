# E1972 - Substitution and length-changing pair laws with unknown target widths

## Question

E1971 predicts familiar target widths and spellings from other
lines, while independent complete-word predictions miss exact
repeats. E1775–77 give useful bounds on exact and edited links
under a more restricted aligned observation with shape supplied.
When width is predicted, a one-sign substitution and a one-sign
insertion or deletion make different predictions about where
related forms occur. Can the length-preserving explanations fit
the two kinds of near repeat at the same observed exact rate?
A calibrated length-changing rival would make variation across
widths relevant in this explicit pair-law family.

## Source and scope

One producer and one auditor pass of E008 strict typed TRAIN
at SHA256 `b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Literal history UNKNOWN_IN_INDEX_COVERAGE, manually reconciled
with E008 and completed E1775–77, E1962 and E1971. Keep old
exact scopes closed. No prior result payload, grammar file,
raw material, protected data, images, historical or outside
sources. Compare published reference moments after execution.

Keep E1971's original whole-line frames and opposite-parity
donors. Fit outside the held physical group fold and handle
the witnesses separately. Every rival receives the same actual
indexed roles and familiar status, while true target widths
and word identities are hidden. Its single-word probabilities
are exactly E1971 BOTH_LOCAL for all compatible familiar words
at that role. Both parity directions are separate conditional
frames. Measure observed identical words, substitution-one
and insertion/deletion-one pairs between distinct lines within
a parity. All familiar cross-line pairs are in the denominator.
Edits are literal codepoint changes in a witness.

## Matched pair laws

Let p be the fixed one-word probability at a given held role.
For each of the two one-edit graphs, define a symmetric joint
flow for neighbors a and b. It is the minimum of p(a) divided
by a's graph degree and p(b) divided by b's graph degree,
rounded downward at 10⁻¹², with zero flow outside edges.
For every word, the total flow out is at most its probability.
Add unused probability on the diagonal. Each law has marginals
p. The undirected edge flow contributes in both directions.
Graph support is defined from other-fold familiar complete words.
The producer groups substitution masks and the auditor enumerates
allowed sign replacements. They independently find indels.

Use the same off-diagonal mass s in both graph laws by scaling
their flows downward. Take s as the minimum of the two graph
capacities and half the nonrepeat probability under independent
p draws. Both graph endpoints have exact-repeat mass 1−s.
Construct a matched-copy endpoint as a mixture of exact shared
identity and independent p draws, also with equality 1−s.
Its remaining near-repeat mass has the independent near-type
proportions. Roles that differ retain independent probabilities
in all laws. Mix each active coupling with the same independent
baseline. A convex mix of the two graph endpoints and independence
can trade substitutions and indels without changing the exact
rate at the same total coupled share.

## Decision

Require at least 200 matched same-role opportunities in 25
physical groups per witness with nonzero flow in both graphs.
Use equal group weights within each witness and validate its
scope separately. Test all shared parameters in each of the
three one-parameter families and in the mixed-edit triangle
for exact, substitution and indel all within ±1 per thousand.
Record individual and common two-view feasibility and every
single-group deletion. Never fit using a supplied true width.

Persist exact count bounds using outward rounding only, and
use rational outward feasibility regions and inward certificates.
COPY_FEASIBLE and SUBSTITUTION_FEASIBLE require a corresponding
inward interval. LENGTH_CHANGE_REQUIRED requires both length-
preserving outward intervals empty and a feasible inward
edit region. ALL_EXCLUDED requires both copy and the entire edit
region empty even outward. Otherwise retain OPEN. Stop aggregate
tests on inadequate support. A feasible model demonstrates pair
capacity at those marginals. It does not establish how the
manuscript was written or a jointly attainable whole-page law.

## Qualification and resources

Check graph identities and duplicate deletion handling, exact
one-word and pair-equality marginals on invented words, independent
rational region construction and both full invented workflows.
Each native phase has a 600-second cap, 512 MiB peak, 4 MiB
result and 1 MiB group checkpoints. Preserve original partials,
close unused passes on failure, and do not retry or backfill.
