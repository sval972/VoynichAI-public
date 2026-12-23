# E2028 — Shared outside spelling and two possible span lengths

## Scope and held information

Read only E008's exact derived strict TRAIN archive
`results/E008/v1/converted_loci.jsonl.gz` at SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
One producer and one auditor for this new question.
Literal history UNKNOWN_IN_INDEX_COVERAGE, reconciled with
E008, E1367/68, E1569/70, E2010 and E2026. Prior exact
phases stay closed. No other input, raw or protected source.

Use E2026's original line geometry, held part, vocabulary
familiarity, original roles and full opposite-parity
familiar donors. Keep the original packed complete-word
law q in 10^12 for all rivals. Use E008's validated
bijective typed to canonical unit maps separately.
The original 30,633/220,169 different-role opportunities,
99/150 scored parts and 3,725/11,085 slots stay identical.
The target widths, active span and spelling are withheld.
Condition the comparison on the same given geometry and
familiarity in both references.

## Complete model

Both shared models favor one template formed by the literal
prefix and suffix outside a single local span. The ordered
pair of strings keeps the split location. The ADD model
admits an emitted span of length zero or one. The REPLACE
model admits length one or two. A word with two or more units
assigns equal probability to each of its eligible lengths and
equal weight to each admissible site within a length. A choice
must leave at least one recorded unit outside the span. An
original one-unit word contributes its own whole-word
identity in a separate class in both laws. Distinct split
locations remain distinct even when their concatenations
look the same. The weight pi(k|w) sums to one. These rules
supply the different but symmetric finite template supports.

For role r let d_r(k)=sum_w q_r(w) pi(k|w), M(k)=min_r d_r(k),
b=sum_k M(k) and R(k)=M(k)/b. Then
`f_r(w|U)=q_r(w)pi(U|w)/d_r(U)` and
`g_r(w)=sum_k R(k)f_r(w|k)`.
Draw U from R and A independently and uniformly up to the
smaller b of the two models in the same part and unit map.
At one part the complete vector law independently emits
each slot given those draws with
`q'_r(w)=q_r(w)+A[f_r(w|U)-g_r(w)]`.
This is normalized and nonnegative by g_r(w)<=q_r(w)/b.
Every q_r is recovered exactly in real arithmetic. IID
is independent draws from the same given q. Fit and
eligibility remain common. Evaluate the law in double
precision with guard checks on normalization. The fixed
point independent event products remain exact.

## Pair event and different predictions

Keep the original exact, one-substitution and one-indel
events. Add one disjoint replacement-only event. Its
words have recorded lengths differing by one and a shared
nonempty outside pair from deleting exactly one unit
from the shorter and two consecutive units from the longer.
The shorter must have length at least two. Reject the
extra event if any pure one-indel operation is possible
from the long spelling to the short spelling. Test it on
the matching map's literal units, preserving all eligible
sites. The replacement law can positively increase such
a pair. The addition law cannot share a template there,
and always predicts at most the corresponding independent
rate for that class. Ordinary indels remain available to
both models where compatible. The complete vector scores
give relative proper likelihood independent of event gates.

Compute each pair's conditional expected event mass
as the independent term plus its centered expansion at
E[A²]=c²/3. Shared-template covariance sums only
matching projected states before subtracting the product
of role-centered terms. Precompute exact graph edges
and matching projected state identities in each fold.
At the model's own b, an activity range from zero to
b² for E[A²] gives a liberal event-specific capacity
envelope. Sum each part's role cells before taking its
most favorable endpoint. Preserve whole-indel and
replacement-only deficits at this best case separately.
The envelope gives one necessary event capacity with any
per-part independent activity. It gives no joint sufficiency.

## Outcome rules

Require 5,000 pair opportunities in 25 physical groups,
with at least 50 parts in 15 groups whose two complete
vector scores differ by more than 1e-9 bits. Report common
event scores regardless of the replacement-only support.
For that event separately require 50 actual occurrences
in at least 15 groups. Missing replacement-only support
means it cannot decide the mechanism or calibrate it.
Use 2,000 whole-group fixed-fit resamples and all deletions.
Seeds 2028000 + 100 per witness + 50 per map + numbered
endpoint. Weight eligible familiar slots equally within
groups and groups equally for the paired complete vector
score. Rate events pool original opportunities within
groups, then weight groups equally. Use .01 bits per word
for point and deletion score margins, 1 per thousand
for rate residuals. Signed results need the full interval
on the same side of zero and the point and deletions
outside the margin. Equivalence requires all values inside.
All other supported results OPEN.

A panel winner needs superiority over both the other
model and IID and equivalence for all four predicted
event rates. Require agreement across both witnesses and
unit maps. Record per-panel failures even when overall
OPEN or UNASSESSABLE. A positive deficit over the
addition hypothesis's structural replacement-only ceiling
excludes that operation at the fixed marginals, even when
the replacement hypothesis fails its own joint criteria.
Retain interval and delete-one scopes without independent
historical classification or inference about meaning.

## Bounded qualification and resources

Reuse the whole-vector Gauss–Legendre rule and grouped
log products. Use two more nodes and an independent positive
form in the auditor. Compute the absent latent mass from the
unrounded complement in the producer and by summing all
absent states directly in the audit. Verify normalization and scope using exact small
examples, positive site distinction and planted evidence
for both designated operations, including a pure insertion
and a one-for-two replacement with the same outside
context. Independently generate the replacement-only
graph via enumerating candidate single-unit replacements
of each adjacent long span and testing the literal inverse.
Audit pair observations and sparse matching-state expected
masses independently. Require agreement of float outputs
within 1e-10 and exact counts and decisions. Verify both
full invented paths before actual execution. Cap 1,080
seconds, 768 MiB, 4 MiB decoded result and 1 MiB progress
per phase. Checkpoint every physical group. No actual
source retry or omitted graph follow-up. Preserve original
partials and retire unused phases after a failure.
Final verification uses new numeric outputs and receipts.
