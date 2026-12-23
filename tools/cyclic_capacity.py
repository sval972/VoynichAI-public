"""Exact packing of strict cyclic classes, independent phase for each uninterrupted stretch."""
from collections import Counter
from functools import lru_cache
from itertools import combinations
from time import monotonic


def check_order(stretches, order):
    n=len(order)
    rank={c:i for i,c in enumerate(order)}
    phases=[]
    transitions=0
    for stretch in stretches:
        prev=first=None
        for c in stretch:
            if c not in rank:
                continue
            cur=rank[c]
            if prev is not None:
                if cur!=(prev+1)%n:return None
                transitions+=1
            else:first=cur
            prev=cur
        phases.append(first)
    return phases,transitions


def optimize(stretches, invisible=False, *, state_cap=500000, time_cap=120):
    started=monotonic()
    weights=Counter("".join(stretches))
    symbols=sorted(weights)
    rank={s:i for i,s in enumerate(symbols)}
    candidates=[]
    edges=set()
    def candidate(order,checked):
        mask=sum(1<<rank[c] for c in order if c is not None)
        candidates.append((mask,order,sum(weights[c] for c in order if c is not None),checked[1]))
    for pair in combinations(symbols,2):
        found=check_order(stretches,pair)
        if found:
            edges.add(pair)
            candidate(pair,found)
    for a,b,c in combinations(symbols,3):
        if {(a,b),(a,c),(b,c)}<=edges:
            for order in ((a,b,c),(a,c,b)):
                found=check_order(stretches,order)
                if found:
                    candidate(order,found)
                    break
    if invisible:
        for c in symbols:
            found=check_order(stretches,(c,None))
            if found:candidate((c,None),found)
    available=0
    by_symbol=[[] for _ in symbols]
    for j,(mask,order,w,n) in enumerate(candidates):
        available|=mask
        for c in order:
            if c is not None:by_symbol[rank[c]].append(j)
    greedy=[]
    occupied=0
    for j in sorted(range(len(candidates)),key=lambda j:-candidates[j][2]):
        m=candidates[j][0]
        if not occupied&m:
            occupied|=m
            greedy.append(j)
    upper=sum(weights[c] for c in symbols if available & 1<<rank[c])
    states=0
    @lru_cache(None)
    def visit(mask):
        nonlocal states
        states+=1
        if states>state_cap or monotonic()-started>time_cap:raise TimeoutError
        if not mask:return 0,()
        p=(mask&-mask).bit_length()-1
        best=visit(mask ^ (1<<p))
        for j in by_symbol[p]:
            bits,_,weight,_=candidates[j]
            if mask&bits!=bits:continue
            tail,path=visit(mask^bits)
            if weight+tail>best[0]:best=weight+tail,(j,*path)
        return best
    cause="exact"
    try: lower,choice=visit(available);upper=lower
    except TimeoutError:
        cause="explicit packing cap"
        choice=greedy
        lower=sum(candidates[j][2] for j in choice)
    witness=[]
    for j in choice:
        _,order,_,_=candidates[j]
        phases,transitions=check_order(stretches,order)
        witness.append(dict(order=list(order),phase=phases,projected_transitions=transitions))
    return dict(mass=sum(weights.values()),weights=weights,lower=lower,upper=upper,exit=cause,
                states=states,invisible=invisible,classes=witness,admissible=[
                    dict(order=list(order),mass=w,transitions=n) for _,order,w,n in candidates])
