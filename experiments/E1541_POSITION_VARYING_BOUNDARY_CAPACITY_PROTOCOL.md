_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1541 — can position-varying boundary strength evade the repetition ceiling?

6 November2026, cycle95block2. Owned algebra and reuse of authored E1539 report;
no manuscript/model/result-payload pass or external acquisition is registered.

## Bounded candidate decision

1. Reject another repeat-distance/order test: E1208/E1209 already find both-lag
   deficits largely supplied by inventory; E1340 and E1510 fail the stricter
   common-support comparisons. Their lag/reference/gate scopes stay parked.
2. Defer arbitrary initial distributions: E1539 explicitly excludes them. A
   different initial word can change repeats, so its stationary-start assumption
   must remain visible. Do not remove a leading position or select a new cohort
   to obtain a better result. A finite counterexample will guard this limit.
3. Select exogenous position-varying boundary strength, with the SAME B at every
   position. This was expressly outside E1539's homogeneous proof. It is not a
   new fitted strength, copying law, budget implementation or E1540 repair.

**Scientific decision:** does changing boundary strength over a line provide an
escape from E1539's cohort expected-repeat constraint at its fixed word laws?
If the SAME ceiling is proved, reuse its existing numerical conclusion with
the widened assumption explicitly stated; if not, retain UNRESOLVED and do not
start a fitted position/strength grid. No new empirical discovery is implied.

## Explicit rivals and prospective derivation

Let B be the fixed productive complete-word law, s(w)=y(w)-a,t(w)=q(w)-b,
c=E_B(st),R0=sum B(w)^2,H=sum B(w)^2 s(w)t(w), and
L=min(1/[a(1-b)],1/[(1-a)b]), with0<a,b<1.
At edge j choose any0<=lambda_j<=L and set
K_j(u,v)=B(v)[1+lambda_j s(u)t(v)]. Start W0~B.
Schedules can depend on N,class,page,position and exogenous randomness, but
are fixed before drawing words and cannot respond to generated identities,
flags, lengths, future stop events or a target inventory. Class stays fixed
within the line and its original mixture prior is unchanged.

For i<j the rank-one product gives
P(W_i=W_j)=R0+H*c^(j-i-1)*product_(k=i..j-1)lambda_k.
Every K_j preserves B. Its nontrivial eigenvalue is lambda_j*c, whose absolute
value<=1 by stochasticity. Infinite vocabulary causes no additional sum: B is
normalized, flags bounded and collision sums absolutely converge.

For c>=0, the sum S of all pair coefficients is nonnegative and bounded by
L*f_N(L*c),f_N(x)=sum_(d=1..N-1)(N-d)x^(d-1).
For c<0, fix each starting position i. Its coefficient series starts lambda_i
and alternates with magnitudes decreasing because |lambda_k*c|<=1. Every
finite partial sum is in[0,lambda_i]. Summing gives0<=S<=(N-1)L=L*f_N(0).
For c=0 only adjacent terms remain. Thus the SAME upper bound is valid:

 min(1,R0+max(H,0)*L*f_N(max(0,L*c))/choose(N,2)).

This excludes a proposed escape by position-dependent positive strength, not
arbitrary nonstationary marginals, initial/terminal weighting, changing B or
class within a line, mixed-sign factors or word-sensitive adaptive kernels.
WORD_IDENTITY_MEMORY remains an explicit counter-rival: a stationary copy
kernel with the same B can exceed the bound. A successful bound does not
validate any earlier failed memory model, language or translation.

## Qualification and outcomes

Commit protocol/code before checks. Exact Fraction controls: independent
stochastic matrix products versus rank-one products for varying schedules,
all complete tiny tails for selected N<=4, c positive/negative/zero, H of both
signs, zero/max/alternating/interior strengths, normalization and invariant
marginals, nonnegative alternating-prefix sums, arbitrary rational schedule
mixtures, stationary memory and nonstationary-start counterexamples. Finite
controls do not establish continuum coverage; the above proof does.

One owned qualification pass, hard90s/256MiB, <=1MiB result; no input payload.
Failure preserves original and parks without rerun or numerical relaxation.
Success=POSITION_VARYING_BOUND_SAME, with report-based reuse of E1539's
COHORT_ONLY constraint and unchanged failed group-sensitivity criterion.
E1540 stays PARKED; its numerical methods/results are not used.

After interpretation/report/records/localcommit, continue a different justified
action. This is one bounded analytic work block, not indefinite preparation.
