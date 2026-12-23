"""Separate exact rational Gamma factors, log-add mixture and count factorials."""
import math
import numpy as np
from tools.E1160_oracle import term
from tools.audit_E1141 import quantile

def mean(vs):return float(np.logaddexp.reduce(vs))-math.log(5)

def leaf(rows):
    xs=[r['word_count']-3 for r in rows];assert xs and all(type(x)is int and x>=0 for x in xs);integer=math.prod(math.factorial(x) for x in xs);return dict(n=len(xs),S=sum(xs),factorial_log_probability=math.log(integer))

def score(groups,mus):
    n=sum(g['n'] for g in groups);s=sum(g['S'] for g in groups);gp=[]
    for g in groups:gp.append(mean([term(g['n'],g['S'],mu) for mu in mus]))
    a=math.fsum(gp);b=mean([term(n,s,mu) for mu in mus]);common=math.fsum(g['factorial_log_probability'] for g in groups);bits=(a-b)/math.log(2);return dict(groups=len(groups),lines=n,excess=s,GROUP_log_probability=a-common,COHORT_log_probability=b-common,gain_bits=bits,pooled_bits_per_line=bits/n)

def bootstrap(groups,mus,seed,budget=lambda:None):
    groups=sorted(groups,key=lambda g:g['group']);rng=np.random.Generator(np.random.PCG64(seed));ix=rng.integers(0,len(groups),size=(2000,len(groups))).tolist();values=[]
    for k,inds in enumerate(ix):
        values.append(score([groups[i] for i in inds],mus)['pooled_bits_per_line'])
        if k%25==0:budget()
    return dict(indices=ix,draws=values,range=dict(low=quantile(values,.025),high=quantile(values,.975)))
