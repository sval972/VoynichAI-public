"""Independent interval contraction/count summation and bootstrap quantiles."""
import math
from fractions import Fraction as F
import numpy as np
from tools.audit_E1141 import quantile

def leaf(rows,folds):
    from tools.E1144_oracle import count_log
    result=[]
    for f in folds:
        common=count_log([r['K'] for r in rows],f['mu']);j=str(f['fold']);result.append(dict(A=common+math.fsum(r['component_log_probabilities'][j]['A'] for r in rows),B=common+math.fsum(r['component_log_probabilities'][j]['B'] for r in rows)))
    return result

def score(groups,priors):
    ps=[F(p) for p in priors];edges=sorted(set([F(0),F(1)]+ps));joint=[];widths=[]
    for lo,hi in zip(edges,edges[1:]):
        mid=(lo+hi)/2;vals=[]
        for g in groups:
            q=np.array([v['A'] if mid<ps[j] else v['B'] for j,v in enumerate(g['fold_class_log_probabilities'])]);vals.append(float(np.logaddexp.reduce(q))-math.log(5))
        joint.append(math.log(float(hi-lo))+math.fsum(vals));widths.append(str(hi-lo))
    independent=[]
    for g in groups:
        terms=[float(np.logaddexp(math.log(float(ps[j]))+v['A'],math.log(float(1-ps[j]))+v['B'])) for j,v in enumerate(g['fold_class_log_probabilities'])];independent.append(float(np.logaddexp.reduce(terms))-math.log(5))
    a=math.fsum(independent);b=float(np.logaddexp.reduce(joint));bits=(a-b)/math.log(2);n=sum(g['observed_words'] for g in groups)
    return dict(groups=len(groups),observed_words=n,group_log_probability=a,cohort_log_probability=b,gain_bits=bits,pooled_bits_per_word=bits/n,interval_widths=widths)

def bootstrap(groups,priors,seed):
    groups=sorted(groups,key=lambda g:g['group']);rng=np.random.Generator(np.random.PCG64(seed));ix=rng.integers(0,len(groups),size=(2000,len(groups))).tolist();values=[]
    for inds in ix:values.append(score([groups[i] for i in inds],priors)['pooled_bits_per_word'])
    return dict(indices=ix,draws=values,range=dict(low=quantile(values,.025),high=quantile(values,.975)))
