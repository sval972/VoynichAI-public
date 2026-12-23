"""Exact shared-U ensemble calibration; independent model index per leaf."""
import math
from fractions import Fraction as F
import numpy as np
from src.statistics.continuous_line import logsum

def cells(priors):
    ps=[F(p) for p in priors]
    if len(ps)!=5 or any(not 0<p<1 for p in ps):raise ValueError('Five interior frozen priors')
    ends=sorted({F(0),F(1),*ps})
    return [(b-a,[(a+b)/2<p for p in ps]) for a,b in zip(ends,ends[1:])]

def leaf(rows,folds):
    from src.statistics.profile_joint_generation import count_log
    if [f['fold'] for f in folds]!=list(range(5)) or not rows:raise ValueError('Complete five-fit leaf')
    values=[]
    for f in folds:
        j=str(f['fold']);count=count_log([r['K'] for r in rows],f['mu'])
        values.append({c:count+math.fsum(r['component_log_probabilities'][j][c] for r in rows) for c in ('A','B')})
    return values

def score(groups,priors):
    cs=cells(priors);ps=[F(p) for p in priors]
    if not groups or any(g['observed_words']<1 or len(g['fold_class_log_probabilities'])!=5 for g in groups):raise ValueError('Positive whole-leaf observations')
    logs=[]
    for g in groups:
        logs.append(logsum([math.log(float(p))+v['A'] for p,v in zip(ps,g['fold_class_log_probabilities'])]+[math.log(float(1-p))+v['B'] for p,v in zip(ps,g['fold_class_log_probabilities'])])-math.log(5))
    terms=[]
    for width,classes in cs:
        ls=[logsum([v['A' if a else 'B'] for v,a in zip(g['fold_class_log_probabilities'],classes)])-math.log(5) for g in groups]
        terms.append(math.log(float(width))+math.fsum(ls))
    group=math.fsum(logs);cohort=logsum(terms);bits=(group-cohort)/math.log(2);words=sum(g['observed_words'] for g in groups)
    return dict(groups=len(groups),observed_words=words,group_log_probability=group,cohort_log_probability=cohort,gain_bits=bits,pooled_bits_per_word=bits/words,interval_widths=[str(w) for w,_ in cs])

def bootstrap(groups,priors,seed):
    groups=sorted(groups,key=lambda g:g['group']);rng=np.random.Generator(np.random.PCG64(seed));indices=rng.integers(0,len(groups),size=(2000,len(groups))).tolist();draws=[score([groups[i] for i in ix],priors)['pooled_bits_per_word'] for ix in indices]
    return dict(indices=indices,draws=draws,range=dict(low=float(np.quantile(draws,.025)),high=float(np.quantile(draws,.975))))
