# E1554 — algebraic urn corollary before manuscript execution

6November2026. No source payload, native statistic or new parameter fit here.
This is an immediate subset of the already registered arbitrary exact-reuse
family, not a new profile, test endpoint or concentration choice.

Let b be any fixed proper fullword fresh component, c(w) nonnegative counts
supported on the fitting dictionary and/or permitted already observed line/page
words, C=sum c(w), alpha>0. Consider the SPECIFIEDkernel

    p(w|history) = (alpha*b(w)+c(w))/(alpha+C).

This is the usual finite-history urn/Dirichlet predictive form, used here as a
mathematical model definition, not historical evidence. Put b_q=sum_{w:q(w)=q}
b(w)>0, C_q=sum_{w:q(w)=q}c(w). Conditioning on the given currentq gives

    p(w|q,history)
      = [alpha*b_q/(alpha*b_q+C_q)] * b(w)/b_q
        + [C_q/(alpha*b_q+C_q)] * c(w)/C_q.

When C_q=0 the copyterm is zero. Both coefficients are nonnegative and sum to1.
For E1554's event E, every w in E is outside fittingV and observedPAGEhistory,
so c(w)=0. Therefore p(E|q,history)<=b(E|q). Mixtures over six components and
latent classes, arbitrary history-dependent positive concentrations or copy
rates/donors remain below max_z b_z(E|q). The zero/fresh concentration limits
also satisfy the same bound when their conditional kernel exists.

The theorem thus covers this full class of line- or page-reset urns at ALL
concentrations, including the corresponding collapsed random-lexicon account.
It cannot distinguish a static random lexicon from its equivalent sequential
urn representation; it supplies no causal evidence of actual copying. It does
not cover arbitrary random lexicon priors, unknown external dictionaries,
cross-page query memory, updated fresh word laws, edited copies or rejection-
renormalization onto unseen types. Count/role/transcription/selection and
conditional-kernel assumptions of the main protocol remain unchanged.

E179/E180/E1133already study fixed ordinary caches with other predictors and
scopes. This corollary does not reopen their strength grids or erase their
losses. E1554's NEWunfamiliar-nearform event, rather than a better fitted cache,
is what allows this all-concentration constraint. A nonpassing native envelope
still leaves the family unresolved; no concentration search follows.
