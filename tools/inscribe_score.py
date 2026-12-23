"""Join after saved forecasts and artificial sensitivity only."""
from collections import Counter,defaultdict
from math import fsum
from statistics import fmean
import random
from inscribe_model import reweight,moved
import inscribe_independent as alt

def best(z):
    top=max(z)
    return tuple(i for i,v in enumerate(z) if top-v<=1e-12)
def compare(z,r,i):
    if r.count(r[0])==len(r):return 0.
    return reweight(z,list(map(int,r)))[i]-z[i]
def avg(rows):return [fmean(v) for v in zip(*rows,strict=True)]
def score(view,model,positions,answers,shared):
    field='gain base_loss list_loss base_accuracy list_accuracy base_top_tie list_top_tie up equal down'.split()
    groups=defaultdict(lambda:defaultdict(list))
    rows=defaultdict(list)
    move=Counter()
    swaps=[]
    for e,r,j in zip(positions,model['questions'],answers,strict=True):
        _,_,idx,h,f,split=e
        p,q=r['p'],r['q']
        assert 0<=j<len(p) and len(p)==len(q)
        a,b=best(p),best(q)
        diff=q[j]-p[j]
        changes=any(x!=r['b'][0] for x in r['b'])
        if changes:move['law']+=1
        move['top']+=a!=b
        weights=[diff,-p[j],-q[j],int(j in a)/len(a),int(j in b)/len(b),float(len(a)>1),float(len(b)>1),
                 float(diff>1e-12),float(abs(diff)<=1e-12),float(diff< -1e-12)]
        tags=['all',split,'new' if r['novel'][j] else 'familiar','unseen_'+str(r['novel'][j]),
              'change' if changes else 'constant']
        if tuple(e) in shared:tags.append('common')
        for tag in tags:groups[tag][h].append(weights)
        values=[compare(p,c,j) for key in ('stress','drops','top') for c in r[key]]
        rows[h].append([diff]+values)
        swaps.append([moved(tuple(map(int,r['b'])),tuple(map(int,v))) for v in r['drops']])
    s={}
    for tag,g in groups.items():
        s[tag]=dict(zip(field,avg([avg(v) for v in g.values() if v])),n=sum(map(len,g.values())),sheets=len(g))
    by={h:avg(v) for h,v in sorted(rows.items())}
    vals=avg(list(by.values()))
    full=vals[0]
    n=len(model['sources'])
    stress=vals[1:100]
    cut=100+n
    lost=dict(zip(model['sources'],vals[100:cut],strict=True))
    top=vals[cut:]
    assert len(top)==len(model['top_counts'])
    means={k:v[0] for k,v in by.items()}
    gathering=lambda h:h.split('-')[0]
    drop={h:fmean(v for k,v in means.items() if k!=h) for h in means}
    dg={z:fmean(v for k,v in means.items() if gathering(k)!=z) for z in sorted(set(map(gathering,means)))}
    rng=random.Random('inscribe/sheets/'+view)
    sims=sorted(fmean(rng.choices(list(means.values()),k=len(means))) for _ in range(2000))
    wins=sum(full-x>1e-12 for x in stress)
    stats=dict(s,stress=stress,wins=wins,stress_ties=sum(abs(full-x)<=1e-12 for x in stress),
               sheet=means,drop_sheet=drop,drop_gathering=dg,drop_source=lost,remove_type=top,
               top_counts=model['top_counts'],movement=move,
               changed_source=dict(zip(model['sources'],map(sum,zip(*swaps,strict=True)),strict=True)),
               bootstrap=[sims[49],sims[1949]],folds=model['folds'])
    stats['pass']=full>=.001 and min(drop.values())>0 and wins>=95 and min(lost.values())>0
    alt.check(stats,model['questions'],positions,answers)
    return stats
