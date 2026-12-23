"""Independent profile event windows and scalar before-update latent mixture."""
import copy,math
from collections import Counter,defaultdict
from fractions import Fraction as F
from tools.E1112_word_oracle import S,END

def fit_components(snapshot,rows,teacher):
    events=[];groups={c:set() for c in ('A','B')};unknown=set()
    for r in rows:
        label=teacher.get(r['group']);(groups[label] if label in groups else unknown).add(r['group']);units=[S,S,*r['original_line'],END]
        for a,b,u in zip(units,units[1:],units[2:]):events.append((label,(a,b),u))
    zero=Counter(u for c,h,u in events);one=defaultdict(Counter);two=defaultdict(Counter)
    for c,h,u in events:one[h[-1]][u]+=1;two[h][u]+=1
    assert dict(zero)==next(r['counts'] for r in snapshot['c0'] if r['role']=='LINE') and dict(one)=={r['previous']:r['counts'] for r in snapshot['c1'] if r['role']=='LINE'} and dict(two)=={tuple(r['context']):r['counts'] for r in snapshot['c2'] if r['role']=='LINE'} and len(events)==snapshot['total'];models={};totals={}
    for label in ('A','B'):
        bins=defaultdict(Counter)
        for c,h,u in events:
            if c==label:bins[h][u]+=1
        model=copy.deepcopy(snapshot);model['c2']=[dict(role='LINE',context=list(h),counts=dict(sorted(v.items()))) for h,v in sorted(bins.items())];models[label]=model;totals[label]=sum(sum(v.values()) for v in bins.values())
    prior=F(len(groups['A'])+1,len(groups['A'])+len(groups['B'])+2)
    return dict(models=models,prior_A_exact=str(prior),fit_known_groups={c:sorted(v) for c,v in groups.items()},unclassified_fit_groups=sorted(unknown),global_lowerorder_fit_events=snapshot['total'],profile_order2_events=totals,unclassified_order2_events=sum(c not in ('A','B') for c,h,u in events),hierarchical_snapshots_common_c0_c1=True)

def add(values):
    m=max(values);return m+math.log(math.fsum(math.exp(v-m) for v in values))

def integrated(line_scores,prior):
    prior=F(prior);fixed=[math.log(float(prior)),math.log(float(1-prior))];posterior=fixed[:];shared=[];independent=[]
    for line in line_scores:
        target=[line[c] for c in ('A','B')];terms=[posterior[i]+target[i] for i in range(2)];score=add(terms);shared.append(score);posterior=[x-score for x in terms];independent.append(add([fixed[i]+target[i] for i in range(2)]))
    return dict(GROUP_STYLE=math.fsum(shared),IID_STYLE=math.fsum(independent),posterior_A=math.exp(posterior[0]))
