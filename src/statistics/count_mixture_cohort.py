"""Same entire-leaf Gamma-mixture marginals, common versus independent lambda."""
import math
import numpy as np
from src.statistics.count_cohort_calibration import term,decision
from src.statistics.shared_count_transport import logmean

def leaf(rows):
    ks=[r['word_count'] for r in rows]
    if not ks or any(type(k)is not int or k<3 for k in ks):raise ValueError('Original eligible counts')
    return dict(n=len(ks),S=sum(k-3 for k in ks),factorial_log_probability=math.fsum(math.lgamma(k-2) for k in ks))

def score(groups,mus):
    if not groups or len(mus)!=5:raise ValueError('All leaves/five fixed means')
    components=[[term(g['n'],g['S'],mu) for mu in mus] for g in groups];group=math.fsum(logmean(xs) for xs in components);n=sum(g['n'] for g in groups);s=sum(g['S'] for g in groups);cohort=logmean([term(n,s,mu) for mu in mus]);facts=math.fsum(g['factorial_log_probability'] for g in groups);bits=(group-cohort)/math.log(2)
    return dict(groups=len(groups),lines=n,excess=s,GROUP_log_probability=group-facts,COHORT_log_probability=cohort-facts,gain_bits=bits,pooled_bits_per_line=bits/n)

def bootstrap(groups,mus,seed,budget=lambda:None):
    groups=sorted(groups,key=lambda g:g['group']);ix=np.random.Generator(np.random.PCG64(seed)).integers(0,len(groups),size=(2000,len(groups))).tolist();values=[]
    for k,indices in enumerate(ix):
        values.append(score([groups[i] for i in indices],mus)['pooled_bits_per_line'])
        if k%25==0:budget()
    return dict(indices=ix,draws=values,range=dict(low=float(np.quantile(values,.025)),high=float(np.quantile(values,.975))))
