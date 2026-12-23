"""Proper whole-sequence mixture numerators for supplied-family refusal.

This is an existing universal-inference construction. One hidden alternative
mechanism is shared across the sequence; it is not resampled for each token.
Exact probabilities here do not calibrate dependent manuscript observations.
"""
from fractions import Fraction as F
from math import prod
from src.statistics.finite_profile_inference import validate_profiles
from src.statistics.composite_profile_refusal import dirichlet_sequence_probability

def exact_probability(x):
    if isinstance(x,bool) or not isinstance(x,(int,F)):raise ValueError('exact rational probability required')
    x=F(x)
    if not 0<=x<=1:raise ValueError('probability outside unit interval')
    return x

def observations_tuple(observations,width):
    obs=tuple(observations)
    if any(isinstance(i,bool) or not isinstance(i,int) or not 0<=i<width for i in obs):raise ValueError('observation outside bins')
    return obs

def mixture_sequence_probability(profiles,observations,multiplicities=None):
    rows=validate_profiles(profiles);obs=observations_tuple(observations,len(rows[0]))
    weights=tuple(multiplicities if multiplicities is not None else (1,)*len(rows))
    if len(weights)!=len(rows) or any(isinstance(w,bool) or not isinstance(w,int) or w<=0 for w in weights):raise ValueError('positive integer description multiplicities required')
    counts=tuple(obs.count(i) for i in range(len(rows[0])))
    likelihoods=tuple(prod((p**n for p,n in zip(row,counts) if n),start=F(1)) for row in rows)
    return sum((w*p for w,p in zip(weights,likelihoods)),F())/sum(weights)

def structured_family_refusal(null_profiles,alternative_profiles,observations,threshold=F(20),multiplicities=None,structured_weight=F(1),alpha=F(1,2)):
    null=validate_profiles(null_profiles);alt=validate_profiles(alternative_profiles)
    if len(null[0])!=len(alt[0]):raise ValueError('null/alternative bin widths differ')
    if isinstance(threshold,bool) or not isinstance(threshold,(int,F)) or threshold<1:raise ValueError('exact threshold at least one required')
    weight=exact_probability(structured_weight);obs=observations_tuple(observations,len(null[0]))
    structured=mixture_sequence_probability(alt,obs,multiplicities)
    general=dirichlet_sequence_probability(obs,len(null[0]),alpha)
    q=weight*structured+(1-weight)*general
    best=max(prod((row[i] for i in obs),start=F(1)) for row in null)
    if not best:return dict(supported=False,structured_probability=structured,general_probability=general,alternative_probability=q,best_family_likelihood=F(),e_value=None,refuse=True,reason='zero_support_under_entire_family',threshold=F(threshold),structured_weight=weight)
    e=q/best
    return dict(supported=True,structured_probability=structured,general_probability=general,alternative_probability=q,best_family_likelihood=best,e_value=e,refuse=e>=threshold,reason='threshold_crossed' if e>=threshold else 'not_rejected',threshold=F(threshold),structured_weight=weight)
