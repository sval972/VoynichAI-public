"""E1121 fixed paired mask component contrasts."""
from collections import defaultdict
from math import fsum
import random
NAMES=('GAP4','MIX','LM');PAIRS={'mix_over_lm':('LM','MIX'),'lm_over_gap':('GAP4','LM')}
def summarize(rows):
    grouped=defaultdict(list)
    for r in rows:grouped[r['group']].append(r)
    groups=[]
    for g,rs in sorted(grouped.items()):
        if len({r['fold'] for r in rs})!=1:raise ValueError('Physical group fold conflict')
        n=sum(r['n_gaps'] for r in rs);loss={m:fsum(r['evaluation'][m]['bits'] for r in rs)/n for m in NAMES};brier={m:fsum(r['evaluation'][m]['brier_sum'] for r in rs)/n for m in NAMES}
        groups.append(dict(group=g,fold=rs[0]['fold'],lines=len(rs),n_gaps=n,losses=loss,brier=brier,gains={k:loss[a]-loss[b] for k,(a,b) in PAIRS.items()}))
    n=sum(r['n_gaps'] for r in rows);out=dict(lines=len(rows),n_gaps=n,groups=groups,
        group_losses={m:fsum(g['losses'][m] for g in groups)/len(groups) for m in NAMES},pooled_losses={m:fsum(r['evaluation'][m]['bits'] for r in rows)/n for m in NAMES},
        group_brier={m:fsum(g['brier'][m] for g in groups)/len(groups) for m in NAMES},pooled_brier={m:fsum(r['evaluation'][m]['brier_sum'] for r in rows)/n for m in NAMES},gains={})
    rng=random.Random(1121);draws={k:[] for k in PAIRS}
    for _ in range(2000):
        chosen=[groups[rng.randrange(len(groups))] for _ in groups]
        for k in PAIRS:draws[k].append(fsum(g['gains'][k] for g in chosen)/len(groups))
    for k,(a,b) in PAIRS.items():
        ordered=sorted(draws[k])
        def q(p):
            x=1999*p;i=int(x);return ordered[i]+(x-i)*(ordered[i+1]-ordered[i])
        out['gains'][k]=dict(equal_group=out['group_losses'][a]-out['group_losses'][b],pooled=out['pooled_losses'][a]-out['pooled_losses'][b],low=q(.025),high=q(.975))
    gain=out['gains']['mix_over_lm'];out['primary']=gain['equal_group']>.005 and gain['low']>0;out['calibration']=out['group_brier']['MIX']<out['group_brier']['LM']
    return out
