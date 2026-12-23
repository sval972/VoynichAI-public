"""E1122 proper full-mask, marginal-cut and expected-count endpoints."""
from math import fsum
from collections import defaultdict
import random
NAMES=('GAP4_FREE','STATE_FREE')
def summarize(rows):
    grouped=defaultdict(list)
    for r in rows:grouped[r['group']].append(r)
    groups=[]
    for g,rs in sorted(grouped.items()):
        if len({r['fold'] for r in rs})!=1:raise ValueError('Physical group crosses evaluation folds')
        n=sum(r['n_gaps'] for r in rs);assert n>0
        loss={m:fsum(r['evaluation'][m]['bits'] for r in rs)/n for m in NAMES};brier={m:fsum(r['evaluation'][m]['brier_sum'] for r in rs)/n for m in NAMES}
        mse={m:fsum(r['evaluation'][m]['count_squared_error'] for r in rs)/len(rs) for m in NAMES};bias={m:fsum(r['evaluation'][m]['count_bias'] for r in rs)/len(rs) for m in NAMES}
        groups.append(dict(group=g,fold=rs[0]['fold'],lines=len(rs),n_gaps=n,losses=loss,brier=brier,count_mse=mse,count_bias=bias,gain=loss['GAP4_FREE']-loss['STATE_FREE']))
    n=sum(r['n_gaps'] for r in rows);out=dict(lines=len(rows),n_gaps=n,groups=groups,
        group_losses={m:fsum(g['losses'][m] for g in groups)/len(groups) for m in NAMES},pooled_losses={m:fsum(r['evaluation'][m]['bits'] for r in rows)/n for m in NAMES},
        group_brier={m:fsum(g['brier'][m] for g in groups)/len(groups) for m in NAMES},pooled_brier={m:fsum(r['evaluation'][m]['brier_sum'] for r in rows)/n for m in NAMES},
        group_count_mse={m:fsum(g['count_mse'][m] for g in groups)/len(groups) for m in NAMES},pooled_count_mse={m:fsum(r['evaluation'][m]['count_squared_error'] for r in rows)/len(rows) for m in NAMES},
        group_count_bias={m:fsum(g['count_bias'][m] for g in groups)/len(groups) for m in NAMES},pooled_count_bias={m:fsum(r['evaluation'][m]['count_bias'] for r in rows)/len(rows) for m in NAMES})
    rng=random.Random(1122);draws=[]
    for _ in range(2000):draws.append(fsum(groups[rng.randrange(len(groups))]['gain'] for _ in groups)/len(groups))
    draws.sort()
    def q(p):
        x=1999*p;i=int(x);return draws[i]+(x-i)*(draws[i+1]-draws[i])
    out['gain']=dict(equal_group=out['group_losses']['GAP4_FREE']-out['group_losses']['STATE_FREE'],pooled=out['pooled_losses']['GAP4_FREE']-out['pooled_losses']['STATE_FREE'],low=q(.025),high=q(.975))
    out['primary']=out['gain']['equal_group']>.01 and out['gain']['low']>0
    out['marginal_calibration']=out['group_brier']['STATE_FREE']<out['group_brier']['GAP4_FREE']
    out['count_calibration']=out['group_count_mse']['STATE_FREE']<out['group_count_mse']['GAP4_FREE']
    return out
