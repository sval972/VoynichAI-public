"""Fixed paired scores and total=placement+count conservation for E1123."""
from collections import defaultdict
from math import fsum
import random
COMPONENTS=('total','placement','count');MODELS=('COUPLED','PRODUCT')
def summarize(rows):
    grouped=defaultdict(list)
    for r in rows:grouped[r['group']].append(r)
    groups=[]
    for group,rs in sorted(grouped.items()):
        if len({r['fold'] for r in rs})!=1:raise ValueError('Physical group crosses folds')
        n=sum(r['n_gaps'] for r in rs)
        if n<=0:raise ValueError('Positive group gap opportunities required')
        losses={m:{c:fsum(r['score']['losses_bits'][m][c] for r in rs)/n for c in COMPONENTS} for m in MODELS}
        gains={c:fsum(r['score']['gains_bits'][c] for r in rs)/n for c in COMPONENTS}
        if abs(gains['total']-gains['placement']-gains['count'])>1e-9:raise ArithmeticError('Group conservation failed')
        groups.append(dict(group=group,fold=rs[0]['fold'],lines=len(rs),n_gaps=n,losses=losses,gains=gains))
    n=sum(r['n_gaps'] for r in rows);out=dict(lines=len(rows),n_gaps=n,groups=groups,gains={},
        group_losses={m:{c:fsum(g['losses'][m][c] for g in groups)/len(groups) for c in COMPONENTS} for m in MODELS},
        pooled_losses={m:{c:fsum(r['score']['losses_bits'][m][c] for r in rows)/n for c in COMPONENTS} for m in MODELS})
    rng=random.Random(1123);draws={c:[] for c in COMPONENTS};maxresidual=0.
    for _ in range(2000):
        chosen=[groups[rng.randrange(len(groups))] for _ in groups]
        means={c:fsum(g['gains'][c] for g in chosen)/len(groups) for c in COMPONENTS};maxresidual=max(maxresidual,abs(means['total']-means['placement']-means['count']))
        for c in COMPONENTS:draws[c].append(means[c])
    if maxresidual>1e-9:raise ArithmeticError('Paired-draw conservation failed')
    for c in COMPONENTS:
        ordered=sorted(draws[c])
        def quantile(p):
            x=1999*p;i=int(x);return ordered[i]+(x-i)*(ordered[i+1]-ordered[i])
        out['gains'][c]=dict(equal_group=fsum(g['gains'][c] for g in groups)/len(groups),pooled=fsum(r['score']['gains_bits'][c] for r in rows)/n,low=quantile(.025),high=quantile(.975))
    out['primary']=out['gains']['total']['equal_group']>.005 and out['gains']['total']['low']>0
    out['placement_support']=out['gains']['placement']['equal_group']>.005 and out['gains']['placement']['low']>0
    out['max_bootstrap_accounting_residual']=maxresidual
    return out
