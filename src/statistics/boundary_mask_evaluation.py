"""Fixed equal-group complete-mask and marginal calibration summaries."""
from collections import defaultdict
from math import fsum
import random
NAMES=('GAP4','WORD_QY')
def summarize(rows):
    grouped=defaultdict(list)
    for r in rows:grouped[r['group']].append(r)
    groups=[]
    for group,rs in sorted(grouped.items()):
        if len({r['fold'] for r in rs})!=1:raise ValueError('Physical group crosses folds')
        n=sum(r['n_gaps'] for r in rs)
        if n<=0:raise ValueError('Positive gap opportunities required for scoring')
        losses={m:fsum(r['evaluation'][m]['bits'] for r in rs)/n for m in NAMES}
        brier={m:fsum(r['evaluation'][m]['brier_sum'] for r in rs)/n for m in NAMES}
        groups.append(dict(group=group,fold=rs[0]['fold'],lines=len(rs),n_gaps=n,losses=losses,brier=brier,
            gain=losses['GAP4']-losses['WORD_QY'],brier_gain=brier['GAP4']-brier['WORD_QY']))
    n=sum(r['n_gaps'] for r in rows)
    result=dict(lines=len(rows),n_gaps=n,groups=groups,group_losses={m:fsum(g['losses'][m] for g in groups)/len(groups) for m in NAMES},
        pooled_losses={m:fsum(r['evaluation'][m]['bits'] for r in rows)/n for m in NAMES},
        group_brier={m:fsum(g['brier'][m] for g in groups)/len(groups) for m in NAMES},
        pooled_brier={m:fsum(r['evaluation'][m]['brier_sum'] for r in rows)/n for m in NAMES})
    rng=random.Random(1120);draws=[]
    for _ in range(2000):draws.append(fsum(groups[rng.randrange(len(groups))]['gain'] for _ in groups)/len(groups))
    draws.sort()
    def quantile(q):
        x=1999*q;i=int(x);return draws[i]+(x-i)*(draws[i+1]-draws[i])
    result['gain']=dict(equal_group=result['group_losses']['GAP4']-result['group_losses']['WORD_QY'],
        pooled=result['pooled_losses']['GAP4']-result['pooled_losses']['WORD_QY'],low=quantile(.025),high=quantile(.975))
    result['brier_gain']=dict(equal_group=result['group_brier']['GAP4']-result['group_brier']['WORD_QY'],
        pooled=result['pooled_brier']['GAP4']-result['pooled_brier']['WORD_QY'])
    result['primary']=result['gain']['equal_group']>.01 and result['gain']['low']>0
    result['calibration']=result['brier_gain']['equal_group']>0
    return result
