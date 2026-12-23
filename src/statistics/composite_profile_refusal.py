"""Universal-inference refusal for a fixed finite IID categorical family.

The proper Dirichlet sequence density divided by the maximum whole-sequence
null likelihood is dominated, under each null, by its likelihood-ratio test
supermartingale. E need not itself be a martingale. Threshold crossing controls
false family rejection, not translation error, and failure to reject proves
nothing about inclusion of an unknown source. No retrospective numerator fit.
"""
from fractions import Fraction as F
from math import prod
from src.statistics.finite_profile_inference import validate_profiles,profile_posterior

def dirichlet_sequence_probability(observations,width,alpha=F(1,2)):
    if isinstance(width,bool) or not isinstance(width,int) or width<=0:
        raise ValueError('positive integer bin width required')
    if isinstance(alpha,bool) or not isinstance(alpha,(int,F)) or alpha<=0:
        raise ValueError('exact positive Dirichlet alpha required')
    alpha=F(alpha);obs=tuple(observations)
    if any(isinstance(i,bool) or not isinstance(i,int) or not 0<=i<width for i in obs):
        raise ValueError('observation indices outside bins')
    counts=tuple(obs.count(i) for i in range(width))
    numerator=prod((alpha+j for c in counts for j in range(c)),start=F(1))
    denominator=prod((width*alpha+j for j in range(len(obs))),start=F(1))
    return numerator/denominator

def family_refusal(profiles,observations,threshold=F(20),alpha=F(1,2)):
    if isinstance(threshold,bool) or not isinstance(threshold,(int,F)) or threshold<1:
        raise ValueError('exact threshold at least one required')
    rows=validate_profiles(profiles);obs=tuple(observations)
    inference=profile_posterior(rows,obs)
    q=dirichlet_sequence_probability(obs,len(rows[0]),alpha)
    best=max(inference['likelihoods'])
    if not best:
        return dict(supported=False,alternative_probability=q,best_family_likelihood=F(),
                    e_value=None,refuse=True,reason='zero_support_under_entire_family',
                    threshold=F(threshold),tied_best_profiles=tuple(range(len(rows))))
    e=q/best
    return dict(supported=True,alternative_probability=q,best_family_likelihood=best,
                e_value=e,refuse=e>=threshold,reason='threshold_crossed' if e>=threshold else 'not_rejected',
                threshold=F(threshold),tied_best_profiles=inference['ties'])
