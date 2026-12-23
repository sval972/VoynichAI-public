"""Exact rational integrated factors; independent cohort/resample arithmetic."""
import math
from fractions import Fraction as F
from functools import lru_cache
import numpy as np
from tools.audit_E1141 import quantile

@lru_cache(maxsize=50000)
def term(n,S,mu):
    assert type(n)is int and n>0 and type(S)is int and 0<=S<=50000
    b=2/F(mu);assert b>0;p,q=b.numerator,b.denominator;value=F(p*p*pow(q,S)*math.factorial(S+1),pow(p+n*q,S+2));return math.log(value.numerator)-math.log(value.denominator)

def score(groups,mus):
    fs={}
    for fold in range(5):
        gs=list(filter(lambda g:g['fold']==fold,groups));assert gs;mu=mus[str(fold)];n=sum(g['n'] for g in gs);s=sum(g['S'] for g in gs);diff=math.fsum([term(g['n'],g['S'],mu) for g in gs]+[-term(n,s,mu)]);old=math.fsum(g['old_count_log_probability'] for g in gs);fs[str(fold)]=dict(groups=len(gs),lines=n,excess=s,GROUP_log_probability=old,COHORT_log_probability=old-diff,gain_bits=diff/math.log(2))
    n=sum(v['lines'] for v in fs.values());bits=math.fsum(v['gain_bits'] for v in fs.values());return dict(folds=fs,lines=n,gain_bits=bits,pooled_bits_per_line=bits/n,negative_folds=sum(v['gain_bits']<0 for v in fs.values()))

def bootstrap(groups,mus,seed):
    by={str(f):sorted((g for g in groups if g['fold']==f),key=lambda g:g['group']) for f in range(5)};rng=np.random.Generator(np.random.PCG64(seed));ix={}
    for f,gs in by.items():ix[f]=rng.integers(0,len(gs),size=(2000,len(gs))).tolist()
    draws=[score([by[f][i] for f in by for i in ix[f][k]],mus)['pooled_bits_per_line'] for k in range(2000)];return dict(indices=ix,draws=draws,range=dict(low=quantile(draws,.025),high=quantile(draws,.975)))
