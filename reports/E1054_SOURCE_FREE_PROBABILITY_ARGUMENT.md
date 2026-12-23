# E1054 — Exact argument for position mixtures

This is mathematics about constructed random variables. No source or manuscript
body is input, and no incomplete generator law is filled in.

Let independent categorical words X_0,...,X_(n-1) have probability vectors p_i.
Choose Z independently with nonnegative weights w_i summing to one on adjacent
positions. Conditional on Z=i, the pair (X_Z,X_(Z+1)) has matrix p_i p_(i+1)^T.
Thus its pooled matrix is Q=sum_i w_i p_i p_(i+1)^T, with marginals
r=sum_i w_i p_i and c=sum_i w_i p_(i+1). Therefore

    Q-r c^T = sum_i w_i (p_i-r)(p_(i+1)-c)^T.

All terms follow by expanding and using the two weighted means. With K positive
weights the centered left columns have the nontrivial relation
sum_i w_i(p_i-r)=0, so the displayed matrix has rank at most K-1 (and also at most
the alphabet dimensions minus one). Zero-weight strata can be discarded for the
proof only; no empirical records are removed. K=1 gives zero. Conditional pair
independence at each fixed position need not survive removal of Z.

For binary words put a_i=P(X_i=1). Q11=sum_i w_i a_i a_(i+1),
r1=sum_i w_i a_i, c1=sum_i w_i a_(i+1). Their difference delta is precisely the
weighted covariance of the two deterministic position profiles. The other three
entries of Q-r c^T are delta, -delta, -delta (with delta again in cell00).
Consequently independence iff delta=0, and total variation is 2|delta|. Equivalently
delta=Q00*Q11-Q01*Q10, because Q sums to one.

For n=5 and a=[1,3,1,3,1]/4, every adjacent product a_i*a_(i+1)=3/16,
and each pooled marginal is 1/2. Q=[3,5,5,3]/16 in row-major order,
delta=-1/16 and TV=1/8. Every complete binary sequence has probability a product
of five numbers from {1/4,3/4}, hence strictly positive. No determinism or sample
estimation is needed for this counterexample. Constant a_i produce independent
pooled marginals; n=2 contains a single adjacent stratum and is also independent.
For a=[1,1,3,3]/4, Q11=13/48, r1=5/12, c1=7/12, delta=1/36 and TV=1/18.

Finally, for any fixed observed finite string s, unrestricted position-specific
categorical laws can assign p_i(s_i)=1. Their joint product assigns probability
one to s while maintaining independence. Choosing these laws after observing s
is a saturated fit, not a prediction. This logical non-identifiability does not
justify using such a family, nor show that any historical system used it. Fixed
laws or justified restrictions and repeated predictive opportunities are needed
for an informative empirical comparison.

## Plain-language explanation

**Question.** Does visible dependence between neighboring categories prove the
mechanism remembers the preceding word?

**Approach.** Start with words drawn separately, but let different positions have
different probabilities. Work out the complete probability table before any sample.

**Findings.** Mixing those positions can create a dependent table. The exact
nondegenerate example above uses no information passed from word to word.

**Limitations.** This does not establish changing probabilities in Voynich or in
the incompletely documented generator. It does not remove the benefits measured
for E011's particular predictor. An exact population identity is not a finite-sample
test, a power calculation, evidence of a cause, or a translation.

**Next step.** Any future empirical null must state whether laws are identical,
how positions are conditioned, and how its restrictions are supported before
evaluation. No retuning or new native evaluation is authorized by this proof.
