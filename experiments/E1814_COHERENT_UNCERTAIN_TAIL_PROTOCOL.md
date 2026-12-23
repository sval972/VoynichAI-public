# E1814 — Can one recorded choice per line remove the edit surplus?

## Decision and exact source

Use the [six-block decision](../reports/RESEARCH_REVIEW_20261108_CROSS_FACE_AND_UNCERTAIN_TAILS.md).
E1813 leaves zero in the interval when each line pair
may choose its readings separately. It did not produce
a consistent choice for each line. Test that unresolved
distinction on the same new line pairs in the joint
E1809 spelling representation, with both fixed reference
laws. The scope is two new E008 derived TRAIN passes.
Exact history UNKNOWN within coverage is reconciled
with E008, E1588, E1640, E1808, E1809 and E1813.
No raw, images, protected data, outside source, earlier
result payloads or native retry.

Keep the E1813 roster, known stock, other-fold word
marginals, documented complete tail choices and copy
score. Every scored line pair touches a previously
omitted uncertain locus. Reuse the guaranteed positive
denominator and support checks. Park more permissive
within-tail combinations and the different two-site
mechanism for a separate question.

## Line consistency and a verified lower bound

A coherent assignment gives each line one recorded
complete tail throughout all its pairs. For a group,
each pair choice has a signed score S and an eligible
count N. Minimize the sum of S divided by the sum of N.
Introduce marginal choice weights for each line and joint
choice weights for each pair. Require each pair marginal
to equal the corresponding line marginal. Allow fractional
weights, which includes every coherent integral assignment.
Use the fractional linear transformation that fixes the
total eligible count after scaling and makes the objective
linear. The count scaling target is the guaranteed positive
group denominator.

The floating solver proposes a rate r and a potential for
each endpoint choice of each pair. Round them to a 10^-9
grid. For any complete line assignment, subtract each
endpoint potential from its pair score residual S minus
r times N, then add the potentials at their lines. The
sum is unchanged. Sum the separate minima of the remaining
pair residuals and the accumulated line potentials. This
is an exact lower bound on the residual for every coherent
assignment. Convert it to a rate bound using the group's
guaranteed or maximum count according to its sign.
Retain the independent-pair lower bound as a floor. If
the solver misses its fixed limits, use that floor and
preserve the solver outcome. The floating answer alone
cannot certify any decision.

## Actual assignments and decision

Start from the recorded all-join, all-split and all-IT
choices, and from the largest line marginals of each
successful relaxation. For each of the two reference
objectives and their equal average, perform at most six
deterministic coordinate sweeps in literal locus order.
Change one line at a time only for strict improvement.
Choose the best completed assignment per objective with
literal tie order. Replay all pairs exactly and evaluate
each of those three complete assignment families under
both reference laws. Keep the actual choices and every
reported rate. These searches do not certify the minimum.

Require 100 new loci, 20 contributing groups and 10,000
guaranteed pair opportunities in both fixed reference
laws. A robust excess needs the exact lower bound above
.005 in the full panel and every deletion, and a positive
lower endpoint from 2,000 physical-group draws with
seeds 1814000 and 1814001. Require both laws.
A coherent witness within ±.005 in full and every
deletion under both laws satisfies the joint score check.
A complete assignment below .005 throughout at least
one law is a separate one-law result. Otherwise retain
the interval. Any witnessed result concerns a necessary
score check and supplies no full exact-copy construction.

Qualify tight and loose relaxations against exhaustive
tiny assignments, sparse cells, exact rounded certificates,
coherent replay and both full invented phases. Verify the
solver and witness budget on invented input. Hard 180
seconds and 512 MiB per phase, under 16 MiB output.
Checkpoint by fold and preserve any original partials.
No independent confirmation, historical reading or meaning.
