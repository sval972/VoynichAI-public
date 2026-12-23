"""All values are equality-class numbers in first-occurrence order within one reading."""
from collections import defaultdict
from itertools import combinations, groupby
from hashlib import sha256
import json


def certificate(rows, labels, capacity, within):
    assert len(rows)==len(labels) and len(set(tuple(r[:3]) for r in rows))==len(rows)
    groups=defaultdict(list)
    for (page,line,rank,sheet,h,line_h),value in zip(rows,labels):
        groups[(page,line) if within else (page,)].append((line,rank,value,line_h if within else h))
    assert all(v==sorted(v) for v in groups.values())
    classes=sorted(set(labels))
    trials=[]
    for fresh in combinations(classes,min(capacity,len(classes))):
        charges=[]
        for group in groups.values():
            seen=set()
            largest=0
            for _,_,value,h in reversed(group):
                seen.add(value)
                largest=max(largest,len(seen.difference(fresh))-h)
            charges.append(largest)
        trials.append([list(fresh),charges,sum(charges)])
    best=min(t[-1] for t in trials)
    return dict(bound=best,first_minimizer=next(t for t in trials if t[-1]==best),
                trials=trials,groups=list(map(list,groups)))


def independent(rows,labels,capacity,within):
    """Bitset suffixes and all subset masks, including undersized fresh sets."""
    blocks=[]
    for _,items in groupby(range(len(rows)),key=lambda i:tuple(rows[i][:2 if within else 1])):
        indices=list(items)
        constraints=[]
        for j,i in enumerate(indices):
            signature=sum(1<<v for v in set(labels[t] for t in indices[j:]))
            constraints.append((signature,rows[i][5 if within else 4]))
        blocks.append(constraints)
    def costs(mask):
        return [max([0]+[(bits & ~mask).bit_count()-h for bits,h in block]) for block in blocks]
    u=max(labels,default=-1)+1
    assert set(labels)==set(range(u))
    all_masks={m:costs(m) for m in range(2**u) if m.bit_count()<=capacity}
    n=min(u,capacity)
    entries=sorted(([i for i in range(u) if m>>i&1],v,sum(v)) for m,v in all_masks.items() if m.bit_count()==n)
    opt=min(map(sum,all_masks.values()))
    return dict(bound=opt,first_minimizer=next(list(t) for t in entries if t[2]==opt),
                trials=[list(t) for t in entries],
                groups=[list(k) for k,_ in groupby(rows,key=lambda r:tuple(r[:2 if within else 1]))])


def panel(rows,labels,solver):
    return {scope:{str(c):solver(rows,labels,c,scope=='line') for c in (3,4)}
            for scope in ('side','line')}


def verdict(reports):
    counts=[reports[w]['side']['4']['bound'] for w in ('IT','ZL')]
    if all(counts):return 'positive in both at four'
    if any(counts):return 'mixed at four'
    if any(reports[w]['side']['3']['bound'] for w in ('IT','ZL')):return 'three-only'
    return 'zero in both at both capacities'


def fixtures(panels):
    # "ab" stands for a fresh nonsingleton; 0..3 for fresh singletons.
    # Start with eight arbitrary words, then legally spin eight nonsingletons.
    # Fresh singleton calls 0..3 plus a copy of 0 are an ordinary trajectory.
    for seq,expected in [([0,1,2,3,0],0),([0,1,2,3,4],1)]:
        rows=[['side',1,8+i,'sheet',0,0] for i in range(len(seq))]
        assert certificate(rows,seq,4,False)['bound']==expected
        assert independent(rows,seq,4,False)==certificate(rows,seq,4,False)
    # Replace the stock after the first four singletons, then copy its oldest
    # element (4). The apparent exception is legal in the restarted history.
    restarted=[4]+['ab']*7
    assert restarted[-8]==4 and 4 not in {0,1,2,3}
    result={}
    for w,rows in panels.items():
        stats={}
        for name,labels in [('all_equal',[0]*len(rows)),('nine',[i%9 for i in range(len(rows))]),
                            ('all_distinct',list(range(len(rows))))]:
            score=panel(rows,labels,certificate)
            assert score==panel(rows,labels,independent)
            stats[name]={s:{c:v['bound'] for c,v in d.items()} for s,d in score.items()}
        assert stats['all_equal']['side']['4']==0<stats['nine']['side']['4']
        assert stats['all_distinct']['line']['4']==0
        result[w]=stats
    return result
