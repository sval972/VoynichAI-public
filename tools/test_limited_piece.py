"""Invented controls. Read no data."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import free_hull_limits as limits
import limited_piece_price as p
import limited_piece_check as v
from itertools import product, combinations
import random


def exact(items):
    # State is union of every used string so far, with explicit skip allowed.
    choices = {frozenset():0}
    for w in items:
        routes = set()
        for marks in product([False,True],repeat=len(w)-1):
            cut = [0]+[i+1 for i,yes in enumerate(marks) if yes]+[len(w)]
            if len(cut)<=4:
                routes.add(frozenset(w[i:j] for i,j in zip(cut,cut[1:])))
        assert set(p.paths(w))==routes=={frozenset(r) for r in v.options(w)}
        nxt = choices.copy()
        for prior,count in choices.items():
            for r in routes:
                nxt[prior|r] = max(nxt.get(prior|r,0),count+1)
        choices = nxt
    return [min(len(items)-size for used,size in choices.items() if len(used)<=k)
            for k in range(len(items)+1)]


def tiny():
    stocks = [''.join(w) for n in range(1,4) for w in product('ab',repeat=n)]
    cases,tests,gaps = 0,0,0
    for n in (1,2,3):
        for items in combinations(stocks,n):
            opt = exact(items)
            assert opt==exact([w[::-1] for w in items])
            init,end,rank=v.basics(items)
            assert rank==p.integer_rank(items)
            base = max(init,end,rank)
            assert base<=opt.index(0)
            rng = random.Random(cases)
            charges = {w:{t:0 for t in sorted(set().union(*p.paths(w)))} for w in items}
            for t in sorted(set().union(*charges.values())):
                remain=31
                for w in items:
                    if t in charges[w]:
                        charges[w][t]=rng.randrange(remain+1)
                        remain-=charges[w][t]
            reverse = {w[::-1]:{t[::-1]:x for t,x in z.items()} for w,z in charges.items()}
            for k,miss in enumerate(opt):
                a=p.stats(charges,31,k)
                assert v.check(items,k,charges,31)==a==v.check(list(reverse),k,reverse,31)
                assert a[0]<=opt.index(0) and max(base-k,a[1])<=miss
                tests+=1
            cases+=1
    for items in [('aaaaaa','ababab','aba'), ('ab','ba','ababa'),('a','b','c','aaa'), ('aaaa',)]:
        opt=exact(items)
        row=p.summarize(items,1,v,steps=10)
        assert row['exceptions']<=opt[1] and row['lower']<=opt.index(0)
        gaps += row['lower']<opt.index(0)
    assert frozenset({'ab'}) in set(p.paths('ababab'))
    assert v.verify_tiling(['ababab'],1,[('ab',)*3])==1
    costs={'aaa':{'a':2,'aa':0,'aaa':3}}
    assert v.check(['aaa'],1,costs,3)==(1,0,2)
    for bad in (-1,4,.5):
        try:
            v.check(['aaa'],1,{'aaa':dict(costs['aaa'],a=bad)},3)
        except AssertionError:
            continue
        raise AssertionError('corrupt')
    print('invented lists, budget checks, four short search misses',cases,tests,gaps,limits.check())


def scale():
    # Twelve arbitrary labels and ten digit images. Repeated zeroes included.
    pieces = ['p'+chr(97+i) for i in range(12)]+['d'+chr(97+i) for i in range(10)]
    paths=[(pieces[i],pieces[12+x//10],pieces[12+x%10]) for i in range(12)
           for x in (0,1,11,22,29)]
    sign = list(map(''.join,paths))
    assert len(set(sign))==60 and v.verify_tiling(sign,22,paths)<=22
    dense = [''.join(w) for w in product('01',repeat=6)][:60]
    assert v.verify_tiling(dense,4,[(w[:2],w[2:4],w[4:]) for w in dense])==4
    rng=random.Random(16122026)
    randoms=sorted({''.join(rng.choices('abcdefghijklmno',k=5+j%6)) for j in range(60)})
    for words in (sign,dense,randoms):
        diag=p.summarize(words,22,v)
        print('invented',diag,limits.check())
        if words is sign:
            assert diag['lower']<=22
        if words is dense:
            assert diag['lower']<=4
        if words is randoms:
            assert diag['lower']>22 and diag['exceptions']>0


if __name__=='__main__':
    assert __debug__
    stop=limits.start()
    tiny()
    scale()
    stop.set()
