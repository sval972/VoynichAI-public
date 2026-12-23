"""Whole-leaf-marginal-matched count calibration control on excluded cohorts."""
import math
from functools import lru_cache
from fractions import Fraction as F
import numpy as np

@lru_cache(maxsize=50000)
def term(n,S,mu):
    if type(n)is not int or n<1 or type(S)is not int or S<0 or S>50000 or F(mu)<=0:raise ValueError('Original positive opportunities/nonnegative excess/frozen mean')
    b=2/F(mu);return 2*math.log(float(b))+math.lgamma(S+2)-(S+2)*math.log(float(b+n))

def score(groups,mus):
    if not groups or any(type(g['fold'])is not int or g['fold']not in range(5) for g in groups):raise ValueError('Original excluded cohorts only')
    fs={}
    for f in range(5):
        gs=[g for g in groups if g['fold']==f]
        if not gs:raise ValueError('All five original cohorts required')
        mu=mus[str(f)];a=math.fsum(term(g['n'],g['S'],mu) for g in gs);b=term(sum(g['n'] for g in gs),sum(g['S'] for g in gs),mu);old=math.fsum(g['old_count_log_probability'] for g in gs);bits=(a-b)/math.log(2)
        fs[str(f)]=dict(groups=len(gs),lines=sum(g['n'] for g in gs),excess=sum(g['S'] for g in gs),GROUP_log_probability=old,COHORT_log_probability=old+b-a,gain_bits=bits)
    n=sum(f['lines'] for f in fs.values());gain=math.fsum(f['gain_bits'] for f in fs.values());return dict(folds=fs,lines=n,gain_bits=gain,pooled_bits_per_line=gain/n,negative_folds=sum(f['gain_bits']<0 for f in fs.values()))

def bootstrap(groups,mus,seed):
    by={str(f):sorted([g for g in groups if g['fold']==f],key=lambda g:g['group']) for f in range(5)};rng=np.random.Generator(np.random.PCG64(seed));ix={f:rng.integers(0,len(gs),size=(2000,len(gs))).tolist() for f,gs in by.items()};draws=[]
    for k in range(2000):draws.append(score([by[f][i] for f in by for i in ix[f][k]],mus)['pooled_bits_per_line'])
    return dict(indices=ix,draws=draws,range=dict(low=float(np.quantile(draws,.025)),high=float(np.quantile(draws,.975))))

def decision(cs):
    if len(cs)!=2:raise ValueError('Both separate witnesses')
    if all(c['point']['pooled_bits_per_line']>.05 and c['range']['low']>0 for c in cs):return 'LEAF_COUNT_INFORMATION_BEYOND_COHORT'
    if all(c['point']['pooled_bits_per_line']<.05 and c['range']['high']<.05 for c in cs):return 'COHORT_COUNT_CALIBRATION_SUFFICIENT_AT_MARGIN'
    return 'UNRESOLVED_LEAF_VS_COHORT_COUNTS'
