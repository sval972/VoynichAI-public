"""Exact finite conditional-profile inference with labelled-prior multiplicity.

This is inference within supplied profiles, not evidence that a profile family
contains the true source. A collapsed class has prior mass proportional to its
number of descriptions; uniformly weighting distinct classes changes the prior.
"""
from fractions import Fraction as F
from math import prod

def _exact(x):
    if isinstance(x,bool) or not isinstance(x,(int,F)):
        raise ValueError('exact rational values required')
    return F(x)

def validate_profiles(profiles):
    rows=tuple(tuple(_exact(p) for p in row) for row in profiles)
    if not rows or not rows[0] or any(len(row)!=len(rows[0]) for row in rows):
        raise ValueError('nonempty equal-width profiles required')
    if any(any(p<0 for p in row) or sum(row,F())!=1 for row in rows):
        raise ValueError('profiles must be nonnegative and normalized')
    return rows

def profile_posterior(profiles, observations, multiplicities=None):
    rows=validate_profiles(profiles)
    obs=tuple(observations)
    if any(isinstance(i,bool) or not isinstance(i,int) or not 0<=i<len(rows[0]) for i in obs):
        raise ValueError('observation indices outside profile bins')
    mult=tuple(multiplicities if multiplicities is not None else (1,)*len(rows))
    if len(mult)!=len(rows) or any(isinstance(m,bool) or not isinstance(m,int) or m<=0 for m in mult):
        raise ValueError('positive integer description multiplicities required')
    counts=tuple(obs.count(i) for i in range(len(rows[0])))
    likelihoods=tuple(prod((p**n for p,n in zip(row,counts) if n),start=F(1)) for row in rows)
    z=sum((m*p for m,p in zip(mult,likelihoods)),F())
    if not z:
        return dict(supported=False,likelihoods=likelihoods,class_posterior=None,
                    single_description_posterior=None,marginal_probability=F(),ties=())
    best=max(likelihoods)
    return dict(supported=True,likelihoods=likelihoods,
                class_posterior=tuple(m*p/z for m,p in zip(mult,likelihoods)),
                single_description_posterior=tuple(p/z for p in likelihoods),
                marginal_probability=z/sum(mult),
                ties=tuple(i for i,p in enumerate(likelihoods) if p==best))

def joint_prediction(profiles, observations, class_posterior):
    rows=validate_profiles(profiles);post=tuple(_exact(p) for p in class_posterior)
    if len(post)!=len(rows) or any(p<0 for p in post) or sum(post,F())!=1:
        raise ValueError('normalized nonnegative class posterior required')
    result=profile_posterior(rows,observations)
    return sum((p*L for p,L in zip(post,result['likelihoods'])),F())
