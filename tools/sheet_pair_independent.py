"""E2412 independent checks of fitting assignments, histories and grade denominators."""
from collections import defaultdict,Counter
from hashlib import sha256
from random import Random
from math import isclose
from statistics import mean
import sheet_pair_model as m


def check(t):
    if not t:
        raise ValueError('forecast audit refused')


def valid(x,i,arm):
    return (arm=='local' or x.rule=='strict') and x.slots[i] is not None


def targets(lines,arm):
    for x in sorted(lines,key=lambda line:(line.page,line.order)):
        for j in range(1,len(x.slots)):
            if valid(x,j,arm) and valid(x,j-1,arm):
                yield x,j


def donors(train,arm,alphabet):
    pool=defaultdict(list)
    originals=Counter()
    for row,j in targets(train,arm):
        a,b=row.slots[j-1:j+1]
        key=((row.hand,row.section,min(4,j-1)),(a[:1],a[-1:],len(a)),1-j%2)
        pool[key].append((row.loc,j,a,b))
        originals[a,b]+=1
    mov=changed=0
    control=Counter()
    for key,block in pool.items():
        n=len(block)
        order=list(range(n))
        rng=Random(sha256(('pair-null-1/'+repr(key)).encode()).digest())
        for i in reversed(range(1,n)):
            j=rng.randrange(i+1)
            order[i],order[j]=order[j],order[i]
        if len({b[2] for b in block})>1:
            mov+=n
        for ix,(loc,slot,a,b) in zip(order,block,strict=True):
            src,pos,c,_=block[ix]
            check(src!=loc or pos-1!=slot)
            control[c,b]+=1
            changed+=int(c!=a)
    expected=originals.total(),mov,changed
    law=m.Law(train,arm,alphabet)
    for i,desired in [(6,originals),(7,control)]:
        check(desired==Counter({(x,y):v for x,c in law.tables[i].items() for y,v in c.items()}))
    check(law.shifts==expected)
    return expected,sum((originals-control).values())


def histories(lines,arm,alphabet):
    # Build page and line prefixes by slicing. No shared generator state.
    priors=Counter()
    earlier=Counter()
    page=None
    seq=m.stream(lines,arm,alphabet)
    for x in sorted(lines,key=lambda y:(y.page,y.order)):
        if page!=x.page:
            page=x.page
            earlier.clear()
        slots=[z if valid(x,i,arm) else None for i,z in enumerate(x.slots)]
        for j,z in enumerate(slots):
            if j>0 and z and slots[j-1]:
                c,y,row=next(seq)
                check(row==x and c.slot==j-1 and c.line==x.loc and y==z)
                last_gap=max((i for i in range(j) if not slots[i]),default=-1)
                recent=tuple(slots[max(j-8,last_gap+1):j])
                check(c.recent==recent and c.last==slots[j-1] and c.before==(slots[j-2] if j>1 else None))
                check(c.seen==earlier+Counter(s for s in slots[:j] if s))
                check(c.place==(x.hand,x.section,min(4,j-1)))
                priors[x.sheet]+=1
        earlier.update(s for s in slots if s)
    check(next(seq,None) is None)
    return priors


def audit(lines,arm,alphabet=m.ABC):
    support=histories(lines,arm,alphabet)
    by={}
    for f in range(5):
        train=[x for x in lines if x.fold!=f]
        test=[x for x in lines if x.fold==f]
        for field in ('sheet','page','group'):
            check({getattr(x,field) for x in train}.isdisjoint({getattr(x,field) for x in test}))
        shifts,diff=donors(train,arm,alphabet)
        check(shifts[0]+sum(1 for _ in targets(test,arm))==support.total())
        by[f]=dict(shifts=shifts,net_replaced=diff)
    return support,by


def after(result,support,by):
    check({h:c['n'] for h,c in result['per_sheet'].items()}==dict(support))
    for f,rec in by.items():
        check(rec['shifts']==result['fit'][f]['training_shifts'])
    s=result['support']['all']
    ratios=[(u['added']-u['base'])/u['n'] for u in result['per_sheet'].values()]
    check(isclose(s['gain'],mean(ratios),abs_tol=1e-11))
    losses=sorted((sum(ratios)-r)/(len(ratios)-1) for r in ratios)
    check(isclose(s['drop_one'][0],losses[0],abs_tol=1e-11) and
          isclose(s['drop_one'][1],losses[-1],abs_tol=1e-11))
