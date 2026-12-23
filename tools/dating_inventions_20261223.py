"""Invented integer times only. No historical inputs or date estimation."""
from fractions import Fraction as Q
from itertools import product


def logical(intervals, shared=False, delay=None, attested=None):
    """All supports required for one writing event, before any dated custody."""
    lower = max(a for a,b in intervals)
    earliest_upper = min(b for a,b in intervals)
    if shared and earliest_upper < lower:
        return None
    bounds = [] if attested is None else [attested]
    if delay is not None:
        bounds.append(earliest_upper+delay)
    upper = min(bounds, default=None)
    return None if upper is not None and upper < lower else (lower,upper)


def brute(intervals,shared,delay,attested,horizon=10):
    out=set()
    for stock in product(*(range(a,b+1) for a,b in intervals)):
        if shared and len(set(stock))>1:
            continue
        for w in range(horizon+1):
            if attested is not None and w>attested:
                continue
            if all(0<=w-t and (delay is None or w-t<=delay) for t in stock):
                out.add(w)
    return out


def check():
    intervals=[(a,b) for a in range(4) for b in range(a,4)]
    count=0
    for rows,s,d,u in product(product(intervals,repeat=2),[False,True],
                              [None,0,1,2,5],[None,0,2,4,9]):
        a=logical(rows,s,d,u)
        expected=set() if not a else set(range(a[0],11 if a[1] is None else a[1]+1))
        assert brute(rows,s,d,u)==expected
        count+=1
    common=((1,3),(2,4))
    for d,u,answer in [(None,None,(2,None)),(2,None,(2,5)),
                       (None,7,(2,7)),(2,7,(2,5)),(4,4,(2,4))]:
        assert logical(common,True,d,u)==answer
    assert all(w in brute(common,True,None,None) for w in [2,9])
    mixed=((1,2),(4,5))
    assert logical(mixed,True) is None and logical(mixed,False)==(4,None)
    assert logical(mixed,False,1) is None and logical(mixed,False,3)==(4,5)
    # A replacement carries later writing. The first attestation covers only the core.
    repaired=common+((8,9),)
    assert logical(repaired,False,None,7) is None
    assert logical(common,True,None,7)==(2,7)
    history={(core,repl) for core,repl in product(range(11),repeat=2)
             if core in brute(common,True,None,7) and repl in brute(repaired[-1:],False,None,None)
             and core<repl}
    assert {c for c,_ in history}==set(range(2,8))
    assert {r for _,r in history}=={8,9,10}
    # Every reported interval covers true stock zero on 19/20 labels.
    # A failure can make even a nonempty intersection miss truth.
    def band(label):
        return (1,2) if label==0 else (0,1)
    for kind,expected in [('independent',Q(19,20)**2),('shared',Q(19,20)),
                          ('distinct',Q(18,20))]:
        pairs = [(i,j if kind=='independent' else i if kind=='shared' else (i+1)%20)
                 for i,j in product(range(20),repeat=2)]
        spans=[logical((band(i),band(j)),True,0) for i,j in pairs]
        assert None not in spans
        assert all(sum(k!=0 for k in col)==380 for col in zip(*pairs))
        covered=sum(a<=0<=b for a,b in spans)
        assert Q(covered,len(spans))==expected
        assert (1,1) in spans if kind!='shared' else (1,1) not in spans
        print(kind,covered,len(spans))
    print('feasible-set checks',count)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('requires checks enabled')
    check()
