"""B/C. Bounded artificial means and complete small allocation checks."""
from itertools import permutations,combinations,product
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from disjoint_profiles import supports,bound,pack,subsets

def delta(x):
    h,p,t=x
    return h-p,h-t,p-t
def transport():
    # Use quarter units; a and b agree on both observed H and T.
    a=(3,2,1)
    ps=range(5)
    bs=[(3,p,1) for p in ps]
    cs=list(product(ps,repeat=3))
    assert delta(a)==(1,2,1)
    for x in cs:
        h,p,t=x
        hp,ht,pt=delta(x)
        assert ht==hp+pt
    for b in bs:
        assert delta(b)[1]==delta(a)[1]
        assert delta(b)[0]+delta(b)[2]==2
    assert delta((3,4,1))[0]<0<delta(a)[0]
    assert delta((3,0,1))[2]<0<delta(a)[2]
    assert delta((1,2,3))==tuple(-x for x in delta(a))
    for eps in range(9):
        # All three section differences bounded between every pair of strata.
        worlds=[(a,b,c) for b,c in product(bs,cs)
                if all(max(values)-min(values)<=eps for values in zip(delta(a),delta(b),delta(c)))]
        for j,(reference,(lo,hi)) in enumerate(zip(delta(a),[(-1,3),(2,2),(-1,3)])):
            for index,(low,high) in ((1,(lo,hi)),(2,(-4,4))):
                seen={delta(triple[index])[j] for triple in worlds}
                assert seen==set(range(max(low,reference-eps),min(high,reference+eps)+1))
    print('9 interaction caps x 625 worlds, both destination strata, all differences verified')

def brute(units,wanted):
    names=list(units)
    def fits(s):return set(wanted)<=set().union(*(units[h] for h in s))
    minimal_sets={s for s in subsets(names) if fits(s) and all(not fits(s-{h}) for h in s)}
    robust=fits(names) and all(fits(set(names)-{h}) for h in names)
    # Every allocation can be extended by assigning unused units to the first sample.
    best=0
    for k in range(1,len(names)+1):
        if any(all(fits([h for h,z in zip(names,seq) if z==j]) for j in range(k))
               for seq in product(range(k),repeat=len(names))):best=k
        else:break
    return minimal_sets,robust,best

def trial(matrix,wanted):
    units=dict(enumerate(matrix))
    req=[frozenset(wanted)]
    edges=supports(req,units)
    hit=bound(req,units)
    n=len(pack(edges,hit))
    e,ok,k=brute(units,wanted)
    assert e==set(edges) and n==k and ok==(len(hit)>=2)
    return ok,k,len(hit)

def allocations():
    alltypes=list(subsets('HPT'))
    targets=('HP','HT','PT','HPT')
    counter=[]
    for n in range(4):
        for rows in product(alltypes,repeat=n):
            triples=[trial(rows,s) for s in targets]
            for ok,k,hits in triples[:3]:assert ok==(k>=2)
            if triples[-1][:2]==(True,1):counter.append(rows)
            if all(t[1]>=2 for t in triples[:3]) and triples[-1][1]<2:
                assert rows in counter
    triangle=tuple(map(frozenset,targets[:3]))
    assert set(counter)==set(permutations(triangle)) and len(counter)==6
    for base,exp in [(triangle,(2,2,2,1)),(('HP','HP','T'),(2,1,1,1)),(('HPT','HPT'),(2,2,2,2))]:
        for renamed in permutations('HPT'):
            code=dict(zip('HPT',renamed))
            for rr in permutations(base):
                units=[{code[x] for x in xset} for xset in rr]
                assert tuple(trial(units,[code[x] for x in z])[1] for z in targets)==exp
    # Every carrier has exactly one profile, so distinct representatives pair by index.
    for ns in product(range(4),repeat=3):
        units=dict(enumerate(''.join(ch*n for ch,n in zip('HPT',ns))))
        for target in targets:
            req=[frozenset(target)]
            cap=min(ns['HPT'.index(k)] for k in target)
            assert cap==len(pack(supports(req,units),bound(req,units)))
    print('585 labelled matrices x four targets, all six triangle exceptions, relabelings verified')
if __name__=='__main__':
    assert __debug__
    transport()
    allocations()
