"""E1118 full-word losses, paired physical-group bootstrap; no data access."""
from collections import defaultdict
from math import fsum,log2
from fractions import Fraction
import random
MODELS=('BASE','IID2','CHAIN2')
PAIRS={'chain_over_iid':('IID2','CHAIN2'),'chain_over_base':('BASE','CHAIN2'),'iid_over_base':('BASE','IID2')}
def loss(p):
    if isinstance(p,str):
        p=Fraction(p)
        if p<=0:raise ValueError('Nonpositive target density')
        return log2(p.denominator)-log2(p.numerator)
    if p<=0:raise ValueError('Nonpositive target density')
    return -log2(p)
def summarize(rows):
    grouped=defaultdict(list)
    for r in rows:grouped[r['group']].append(r)
    groups=[]
    for g,rs in sorted(grouped.items()):
        assert len({r['fold'] for r in rs})==1
        losses={m:fsum(loss(r['p'][m]) for r in rs)/len(rs) for m in MODELS}
        groups.append(dict(group=g,fold=rs[0]['fold'],n=len(rs),losses=losses,gains={k:losses[a]-losses[b] for k,(a,b) in PAIRS.items()}))
    result=dict(n=len(rows),groups=groups,token_losses={m:fsum(loss(r['p'][m]) for r in rows)/len(rows) for m in MODELS},
                group_losses={m:fsum(g['losses'][m] for g in groups)/len(groups) for m in MODELS},gains={})
    draws={k:[] for k in PAIRS};rng=random.Random(1118)
    for _ in range(2000):
        sample=[groups[rng.randrange(len(groups))] for _ in groups]
        for k in PAIRS:draws[k].append(fsum(g['gains'][k] for g in sample)/len(sample))
    for k,(a,b) in PAIRS.items():
        ordered=sorted(draws[k])
        def quantile(q):
            x=q*1999;i=int(x);return ordered[i]+(x-i)*(ordered[i+1]-ordered[i])
        result['gains'][k]=dict(equal_group=result['group_losses'][a]-result['group_losses'][b],
            token=result['token_losses'][a]-result['token_losses'][b],low=quantile(.025),high=quantile(.975))
    return result
