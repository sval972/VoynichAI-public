# E2019 — A three-spelling seed must produce enough actual edit triangles

## Source and opportunities

Use strict E008 derived TRAIN, SHA256
b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8.
One producer and one auditor. Literal history UNKNOWN_IN_INDEX_COVERAGE
reconciled with E008, E1942, E1985, E2010, E2012 and E2018 original scopes.
No past result body, original transcription, image, protected, outside
or historical source. Preserve original grouping and separate witnesses.
Retain the 183 page records, 252 held parity parts and original familiar
cross-role pair anchors 30,633 and 220,169. Preserve both original
edit graphs from E2010, equal word identity, role slots, smoothing and
opposite-parity familiar donors. The held width is unknown as before.

Select every triple of familiar slots on distinct recorded lines in
one held part. Each triple has exactly one first, one interior and
one final slot. Score its three projected pairs. A given different-role
pair is used as many times as the missing-role slot can be placed on
another line. Use this same triple weighting in all pair, triangle and
probability summaries. A raw triangle is three distinct forms with
all three pairs near under the fixed unit graph. Count substitutions
and insertions/deletions in their original disjoint pair categories.
The held layout, eligibility and donor records are given conditions.

## Necessary triangle rate

Use E1997's independent common-seed law and E2018's exact
weight a=99/70. Preserve each assigned q_r and the common mass b
with normalized common law R. Seed distributions P_j have mean R,
fixed nonnegative amplitudes alpha_j summing to at most b and
support of at most three forms. Conditional slot law is
q_r + sum_j alpha_j(P_j-R). Lines are conditionally independent
given the seeds. Let E and N be the equality and near probabilities
of two draws from one spelling distribution P. Let T(P) be the
all-near probability of three draws.

On a path or sparser set N(P)-a*E(P) <= 0 by E2018.
On a complete triangle, N(P)=1-E(P) and
T(P)=1-3E(P)+2*sum_w P(w)^3. Since E(P)>=1/3 and the cubic
sum is at least E(P)^2, T(P)+(1+a)*E(P) >= 1.
Thus T(P) >= max(0, N(P)-a*E(P)) in either case.
Also T(P) <= 2/9 for at most three forms.

At a given part let d be the signed observed pair lift after
the favorable cap b^2*max(0,a*E(R)-N(R)). At the model
expectation, d <= sum_j alpha_j^2 * E_state[T(P_j)].
The role-specific remainder q_r-sum_j alpha_j*R is
nonnegative. Decomposing the three slot probabilities leaves
an all-three-same-seed component. The raw triangle probability
is therefore at least sum_j alpha_j^3*E_state[T(P_j)].
Cauchy's inequality gives the population condition

    mean_raw_triangle >= (9/2)*max(0,mean_d)^2/mean_b.

The means use the same positive weights over parts and groups.
Cauchy's inequality applies jointly over parts and seeds with
weights proportional to the part weight times E_state[T(P_j)].
The sum of those weights times alpha_j is at most (2/9)*mean_b.
A zero aggregate common mass gets the conservative floor zero
for this triangle requirement. No consistency of a fixed bound
on one graph is imported to the other graph.

## Predeclared comparison

Use exact Q=10^12 packed marginal products and integers for all
three role-pair projections. Divide their signed counts by
3*N*70*Q^2 for N eligible triples. The cap uses that exact
triple projection denominator. Pool counts by triples within each
physical group, then give supported groups equal weight. Require
5,000 eligible triples and 20 groups per witness before deciding.
No gate on observed triangles or pair sign. Compute the floor
before subtracting the observed raw triangle rate. The practical
margin is .0001 triangles per opportunity, or .1 per thousand.
A positive mean and every deletion above the margin, with positive
lower interval, excludes the named at-most-three model on that
fixed graph. Evaluate the nonlinear bound anew in each of 2,000
whole-group resamples at seeds 2019000 and 2019100, plus one for
canonical units. Save both pair and triangle components.
Require both unit panels for a witness-level robust exclusion.
The full tested model is still open when the necessary bound is
met. A coverage failure is UNASSESSABLE. No extrapolation to a
reading, a causal word lineage or a physical glyph sequence.

## Independent calculation and resource bounds

Use same-line collision subtraction for producer counts.
Independently sum over two distinct lines and the remaining
eligible positions in the auditor, with reversed graph triangle
traversal. Independently reassemble original pair totals.
Verify explicit slot enumeration, cases with repeated line shares,
both graph conventions, no-triangle and true-triangle cases,
aligned pair coefficients, a known feasible three-seed mixture
and formulated positive violations. Both full invented phases
must complete. Local CPU. Cap each phase at 600 seconds,
512 MiB working set, 4 MiB decoded output and 1 MiB flushed
checkpoints. Preserve original failures and retire unused passes.
No native retry or backfill. Final checks use the new outputs.
