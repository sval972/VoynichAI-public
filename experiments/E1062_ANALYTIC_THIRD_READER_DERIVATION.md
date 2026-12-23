_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1062 — Conditional three-reader inversion and its limit

All variables and tables here are constructed; no annotation or physical truth
is observed. Assume binary hidden T, p in(0,1), and three conditionally independent
binary reader judgments. Informative gaps dj=aj-fj are positive, with the stronger
registered orientation aj>1/2 and fj<1/2. Write v=p(1-p).

For each reader E[Rj|T]=fj+dj*T. Conditional independence and centering imply
cjk=v*dj*dk and t=v*(1-2p)*d1*d2*d3. Therefore
t^2+4c12c13c23=v^2*(d1*d2*d3)^2*((1-2p)^2+4v)
=v^2*(d1*d2*d3)^2, because(1-2p)^2+4v=1.
Its positive square rootD=v*d1*d2*d3. Thus t/D=1-2p and D/c23=d1,
with cyclic versions for the other gaps. The registered moment formulas follow.
Positive gap direction removes the sign/label ambiguity within this model class.
Zero covariance or noninformative components do not satisfy this derivation.

Independently, let A's columns be reader1conditional distributions givenT=0,1;
B likewise for reader2. Then S=A*diag(1-p,p)*B^T and
of A. The first marginal gives p; A^-1*S gives reader2conditionals. Both methods
must reconstruct the entire eight-cell observed table, not just selected moments.

The rational implementations explicitly refuse non-rational square roots rather
than approximating or silently restricting a real dataset. All registered grid
parameters and their recovered roots are rational by construction. Exact recovery
on this grid checks the implementation; the algebra states its supplied premises.

For the assumption counterexample, first generate three independent noisy readers
of a balanced hidden T with80%accuracy. Now define another hidden reference
T'=R1 XOR an independent10%flip, without changing observed answers. Marginalizing
T' leaves the same complete triple table. Relative toT', reader1accuracy is90%;
each other reader's accuracy is0.9*0.68+0.1*0.32=0.644=161/250. Each latent
reference has positive/informative reader alignment, but they are distinct models
of an unobserved reference. UnderT', conditional covariance of readers2and3 is
4329/62500 for either reference state, so conditional independence is false.
Exact observed-table reconstruction alone cannot certify the unobserved assumption.

This does not identify actual reader truth, prove human errors correlated or
require perfect segmentation. A future physical study needs separately justified
assumptions/reference evidence for accuracy, or should limit its claims to
repeatability and explicit alternatives. Six uncollected cases are not a known
population joint table; no finite-sample estimator or collection protocol follows.
