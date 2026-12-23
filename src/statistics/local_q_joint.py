"""E1110 conditional q decoration, exact pair means, finite references."""
from collections import Counter,defaultdict
from fractions import Fraction
import hashlib
import random

def prepare(ledger):
    cells=defaultdict(list);lines=defaultdict(list)
    for i,row in enumerate(ledger):
        cells[(row['page'],tuple(row['base']),row['role'],row['y'])].append(i)
        lines[(row['page'],row['locus'])].append(i)
    ordered=[];slot_cells=[None]*len(ledger)
    for context,slots in sorted(cells.items()):
        k=sum(ledger[i]['q'] for i in slots)
        cell=dict(context=context,slots=slots,n=len(slots),k=k,variable=0<k<len(slots))
        if not context[1]:
            assert not cell['variable']
        for i in slots:
            slot_cells[i]=len(ordered)
        ordered.append(cell)
    lineplan=[]
    for key,slots in sorted(lines.items()):
        slots.sort(key=lambda i:ledger[i]['index'])
        if [ledger[i]['index'] for i in slots]!=list(range(1,len(slots)+1)):
            raise ValueError('Missing/duplicate original target index')
        groups={ledger[i]['group'] for i in slots}
        if len(groups)!=1:
            raise ValueError('Line group mismatch')
        lineplan.append(dict(page=key[0],locus=key[1],group=next(iter(groups)),slots=slots))
    movable={i for c in ordered if c['variable'] for i in c['slots']}
    movablegroups={ledger[i]['group'] for i in movable}
    movablelines=sum(any(i in movable for i in line['slots']) for line in lineplan)
    support=dict(slots=len(ledger),cells=len(ordered),lines=len(lineplan),movable_slots=len(movable),
        movable_groups=len(movablegroups),movable_lines=movablelines,
        ready=len(movable)>=50 and len(movablegroups)>=5 and movablelines>=10,
        group_movable_slots=dict(sorted(Counter(ledger[i]['group'] for i in movable).items())))
    return dict(cells=ordered,slot_cells=slot_cells,lines=lineplan,original=[int(r['q']) for r in ledger],support=support)

def score(plan,bits):
    grouped=defaultdict(lambda:dict(all_pairs=0,adjacent=0))
    for line in plan['lines']:
        values=[bits[i] for i in line['slots']]
        k=sum(values)
        grouped[line['group']]['all_pairs']+=k*(k-1)//2
        grouped[line['group']]['adjacent']+=sum(a*b for a,b in zip(values,values[1:]))
    return dict(all_pairs=sum(g['all_pairs'] for g in grouped.values()),
                adjacent=sum(g['adjacent'] for g in grouped.values()),groups=dict(sorted(grouped.items())))

def expectations(plan):
    cache={};grouped=defaultdict(lambda:dict(all_pairs=Fraction(0),adjacent=Fraction(0)))
    def pair(i,j):
        a,b=sorted((plan['slot_cells'][i],plan['slot_cells'][j]))
        if (a,b) not in cache:
            ca,cb=plan['cells'][a],plan['cells'][b]
            value=Fraction(ca['k']*(ca['k']-1),ca['n']*(ca['n']-1)) if a==b else Fraction(ca['k']*cb['k'],ca['n']*cb['n'])
            cache[a,b]=value
        return cache[a,b]
    for line in plan['lines']:
        slots=line['slots'];group=line['group']
        for i,left in enumerate(slots):
            for right in slots[i+1:]:
                grouped[group]['all_pairs']+=pair(left,right)
        for left,right in zip(slots,slots[1:]):
            grouped[group]['adjacent']+=pair(left,right)
    return dict(all_pairs=sum((v['all_pairs'] for v in grouped.values()),Fraction(0)),
                adjacent=sum((v['adjacent'] for v in grouped.values()),Fraction(0)),groups=dict(sorted(grouped.items())))

def draw(plan,seed):
    rng=random.Random(seed);bits=plan['original'].copy()
    for c in plan['cells']:
        if not c['variable']:
            continue
        labels=[0]*(c['n']-c['k'])+[1]*c['k']
        rng.shuffle(labels)
        for slot,value in zip(c['slots'],labels):
            bits[slot]=value
    return bits

def digest(bits):
    return hashlib.sha256(bytes(bits)).hexdigest()

def summarize(observed,expected,replicates):
    result={}
    for name in ('all_pairs','adjacent'):
        values=[r[name] for r in replicates];ordered=sorted(values);mean=expected[name]
        obs=observed[name];den=mean.denominator;num=mean.numerator
        distance=abs(obs*den-num)
        result[name]=dict(observed=obs,exact_mean=str(mean),excess=float(obs-mean),
            upper_rank=str(Fraction(1+sum(v>=obs for v in values),len(values)+1)),
            lower_rank=str(Fraction(1+sum(v<=obs for v in values),len(values)+1)),
            two_sided_rank=str(Fraction(1+sum(abs(v*den-num)>=distance for v in values),len(values)+1)),
            reference_mean=sum(values)/len(values),minimum=min(values),maximum=max(values),
            quantiles={str(q):ordered[int(q*(len(ordered)-1))]+(q*(len(ordered)-1)%1)*
                (ordered[min(int(q*(len(ordered)-1))+1,len(ordered)-1)]-ordered[int(q*(len(ordered)-1))]) for q in (.025,.5,.975)})
    return result
