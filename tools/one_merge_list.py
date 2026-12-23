"""Finite list certificates for panels with zero or one local sign collision."""
from collections import Counter
from itertools import combinations

from tools.private_list_solver import construction


def profile(bag):
    return tuple(sorted(Counter(bag).values()))


def options(panel):
    symbols=sorted({x for bag in panel for x in bag})
    base=Counter(map(profile,panel))
    choices=[(None,base)]
    maximum_affected=0
    for a,b in combinations(symbols,2):
        hist=base.copy()
        affected=0
        for bag in panel:
            if a in bag and b in bag:
                affected+=1
                hist[profile(bag)]-=1
                hist[profile([a if x==b else x for x in bag])]+=1
        maximum_affected=max(maximum_affected,affected)
        choices.append(((a,b),+hist))
    return choices,maximum_affected


def larger(x,y):
    return tuple(map(max,x,y))


def mapped_witness(panels,pairs,work):
    collapsed=[]; bridges=[]
    for panel,pair in zip(panels,pairs,strict=True):
        labels=sorted({s for w in panel for s in w})
        assert labels==list(range(len(labels)))
        reduced=[pair[0] if pair and s==pair[1] else s for s in labels]
        ids={s:i for i,s in enumerate(sorted(set(reduced)))}
        bridge=[ids[s] for s in reduced]
        collapsed.append([[bridge[s] for s in w] for w in panel])
        bridges.append(bridge)
    result=construction(collapsed,work)
    keys=[[key[s] for s in bridge] for key,bridge in zip(result["maps"],bridges,strict=True)]
    return dict(maps=keys,items=result["items"])


def solve(panels,*,splits=500,branches=20000,checkpoint=None):
    all_ops,affected=zip(*(options(p) for p in panels))
    patterns=sorted({s for row in all_ops for _,h in row for s in h})
    banks=[];pairs=[]
    for row in all_ops:
        variants={}
        for pair,h in row:
            v=tuple(h[s] for s in patterns)
            if v not in variants:variants[v]=pair
        banks.append(list(variants))
        pairs.append(list(variants.values()))
    lengths=sorted(set(map(sum,patterns)))
    groups=[[i for i,p in enumerate(patterns) if sum(p)==n] for n in lengths]
    demands=[max(sum(len(b)==n for b in p) for p in panels) for n in lengths]
    floor_length=sum(demands)
    forced=tuple(max(min(v[j] for v in bank) for bank in banks) for j in range(len(patterns)))
    identity=[bank[0] for bank in banks]
    original=sum(map(max,zip(*identity)))
    affected_floor=original-sum(affected)
    def bound(v):
        return max(affected_floor,sum(max(n,sum(v[i] for i in ix)) for ix,n in zip(groups,demands)))
    def objective(idx):
        return sum(map(max,zip(*(bank[j] for bank,j in zip(banks,idx,strict=True)))))
    best=[0]*len(banks)
    for _ in range(3):
        for i,bank in enumerate(banks):
            trial=best.copy()
            def order(j):
                trial[i]=j
                return objective(trial),j
            best[i]=min(range(len(bank)),key=order)
    upper=objective(best)
    proof=None; expansions=0; children=0
    witness=mapped_witness(panels,[None]*len(panels),False)
    def result(tree,low):
        return dict(length_floor=floor_length,identity_profile_floor=original,
                    max_affected=list(affected),profile_lower=low,profile_upper=upper,
                    attaining_choices=[p[j] for p,j in zip(pairs,best,strict=True)],
                    tree=tree,construction=witness)
    if checkpoint:checkpoint(result(None,bound(forced)))
    def visit(v):
        nonlocal upper,best,expansions,children
        low=bound(v)
        if low>=upper:return None,low
        absent=[]; compatible=[]
        for i,bank in enumerate(banks):
            fits=[j for j,opt in enumerate(bank) if all(a<=b for a,b in zip(opt,v))]
            compatible.append(fits[0] if fits else None)
            if not fits:
                raised=sorted({larger(v,opt) for opt in bank})
                absent.append((len(raised),i,raised))
        if not absent:
            cost=objective(compatible)
            if cost<upper:upper,best=cost,compatible
            return None,low
        n,i,raised=min(absent)
        if expansions>=splits or children+n>branches:
            return None,low
        expansions+=1;children+=n
        refined={}; bounds=[]
        for j,w in enumerate(raised):
            sub,l=visit(w)
            if sub is not None:refined[str(j)]=sub
            bounds.append(l)
        return [i,refined],min(bounds)
    proof,low=visit(forced)
    if checkpoint:checkpoint(result(proof,low))
    for choice in ([p[j] for p,j in zip(pairs,best,strict=True)], [None]*len(panels)):
        alternative=mapped_witness(panels,choice,True)
        if len(alternative["items"])<len(witness["items"]):witness=alternative
        if len(witness["items"])<=30:break
    return result(proof,low)
