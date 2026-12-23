# Exact bounds in the constructed E1061 model

This is an algebraic statement about the registered hypothetical pair table,
not a finding about OP013's uncollected judgments or physical writing.

Let dj=aj-fj>0. Observed reader-positive marginals1/2 force
fj=1/2-p*dj and aj=1/2+(1-p)*dj. Conditional independence gives observed
covariance c=p(1-p)d1d2=17/50-1/4=9/100.

Conditional probabilities between0and1 require
dj<=D=1/(2*max(p,1-p)). With positive dj this also makes both sensitivities
and specificities strictly greater than1/2. Necessity is
c<=p(1-p)D^2=min(p,1-p)/(4*max(p,1-p)).
For p<=1/2 this is4c(1-p)<=p, hence p>=9/34; for p>=1/2 it gives
p<=25/34. Conversely for any p in that closed interval set d1=D and
d2=c/[p(1-p)D]. Both gaps are positive and at mostD, so these formulas
produce a legal model with both marginals1/2 and covariancec. Those quantities
fix the whole binary pair table, proving sufficiency rather than just sampled
grid feasibility. Boundary witnesses are retained separately from strictly
interior primary witnesses.

An individual reader's accuracy is
Aj=p*aj+(1-p)*(1-fj)=1/2+2p(1-p)dj.
Since the other gap is at mostD, dj>=c/[p(1-p)D], hence
Aj>=1/2+2c/D=1/2+4c*max(p,1-p)>=1/2+2c=17/25.
Accuracy is at most1 because it is a probability. Both endpoints are attained
at p=1/2: (dj,dother)=(9/25,1) gives17/25, and (1,9/25) gives1.
The primary witnesses have all conditional error probabilities strictly inside
their bounds, demonstrating nonidentifiability without deterministic readers.

These are feasible-set statements under the explicitly assumed latent model.
They are not confidence intervals or finite-sample estimates, do not establish
actual conditional independence, and do not justify transferring binary coding
to the packet's uncertain/multiple response categories. Two readers can supply
useful repeatability observations with alternatives; their agreement alone does
not specify their physical accuracy under this uncalibrated design.
