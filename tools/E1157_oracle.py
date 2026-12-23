"""Alternate log-add contraction and stratified physical-group resampling audit."""
import math
from fractions import Fraction as F
import numpy as np
from tools.audit_E1141 import quantile

def fold_score(groups,prior):
    assert groups;pi=F(prior);la=math.log(float(pi));lb=math.log(float(1-pi));a=[g['class_log_sums']['A'] for g in groups];b=[g['class_log_sums']['B'] for g in groups];common=math.fsum(g['common_count_log_probability'] for g in groups);groupstyle=math.fsum(float(np.logaddexp(la+x,lb+y)) for x,y in zip(a,b));cohortstyle=float(np.logaddexp(la+math.fsum(a),lb+math.fsum(b)));return dict(groups=len(groups),observed_words=sum(g['observed_words'] for g in groups),common_count_log_probability=common,group_log_probability=common+groupstyle,cohort_log_probability=common+cohortstyle,gain_bits=(groupstyle-cohortstyle)/math.log(2))
def score(groups,priors):
    result={}
    for f in range(5):result[str(f)]=fold_score([g for g in groups if g['fold']==f],priors[str(f)])
    words=sum(v['observed_words'] for v in result.values());bits=math.fsum(v['gain_bits'] for v in result.values());return dict(folds=result,observed_words=words,gain_bits=bits,pooled_bits_per_word=bits/words,negative_folds=sum(v['gain_bits']<0 for v in result.values()))
def bootstrap(groups,priors,seed):
    strata={str(f):sorted((g for g in groups if g['fold']==f),key=lambda g:g['group']) for f in range(5)};rng=np.random.Generator(np.random.PCG64(seed));indices={}
    for f,gs in strata.items():indices[f]=rng.integers(0,len(gs),size=(2000,len(gs))).tolist()
    draws=[]
    for k in range(2000):
        sample=[]
        for f in strata:
            assert len(indices[f][k])==len(strata[f]);sample.extend(strata[f][j] for j in indices[f][k])
        draws.append(score(sample,priors)['pooled_bits_per_word'])
    return dict(indices=indices,draws=draws,range=dict(low=quantile(draws,.025),high=quantile(draws,.975)))
