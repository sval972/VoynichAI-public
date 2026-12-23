"""Independent alternatives, no archived distributions or fitted data."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys

HERE = Path(__file__).absolute().parent
sys.path.extend(map(str,(HERE,HERE.parent)))
import core
import conditional_group_dispersion as one


def frame(name,uneven):
    groups,K = one.layout(name)
    if uneven:
        u,v = (15,1) if name=='ZL' else (40,0)
        ns,nf,G,N,S,d,expected = one.CASES[name]
        rest = [6]*(ns-u)+[4]*(nf-v)
        deal = [[6]*u+[4]*v]+[rest[i::G-1] for i in range(G-1)]
        alt = [tuple((s,s//2,s//2) for s in row) for row in deal]
        assert Counter(x for row in groups for x in row)==Counter(x for row in alt for x in row)
        assert all(alt) and len(alt)==len(groups)==G and sum(map(len,alt))==S
        assert sum(sum(n for n,y,q in row) for row in alt)==N
        assert sum(deal[0])==(94 if name=='ZL' else 240)
        assert K==expected
        groups = alt
    return [(0,row) for row in one.base(groups)],K


def independent(groups,K):
    laws = [one.conditional(one.enumerate_law(groups,arm),K)
            for arm in ([F(2,3)],(1,16),(2,8))]
    ref = laws[0]
    points = dict.fromkeys(ref,0)
    for i in range(len(groups)):
        m = sum(x[i]*p for x,p in ref.items())
        v = sum((x[i]-m)**2*p for x,p in ref.items())
        if v:
            for x in ref:
                points[x] += min(16,(x[i]-m)**2//v)
    expected = [[F()]*4 for _ in laws]
    for x,t in points.items():
        h = sum(p for y,p in ref.items() if points[y]>=t)<=F(1,20)
        l = sum(p for y,p in laws[1].items() if points[y]<=t)<=F(1,20)
        slot = 2 if h and l else 0 if h else 1 if l else 3
        for out,law in zip(expected,laws):
            out[slot] += law[x]
    return tuple(map(tuple,expected))


def test():
    a,b,c,d,e = (2,1,1),(4,2,2),(3,3,1),(3,2,2),(4,0,3)
    cases = [((c,),(e,)),((a,),(b,),(c,d)),((a,b),(b,),(a,)),
             ((a,),(a,),(a,),(a,)),((b,b),(d,),(b,),(e,)),((d,d),(b,b),(c,a)),
             ((b,b),(b,b),(b,b)),((a,a,a),(a,a),(a,),(a,a))]
    checked = 0
    for groups in cases:
        rows = one.base(groups)
        offsets = [next(i for i,w in enumerate(row) if w) for row in rows]
        for K in range(sum(offsets),sum(len(row)-1 for row in rows)+1):
            panels = [(o,row[o:]) for o,row in zip(offsets,rows)]
            answer = core.calculate(panels,K)
            assert answer[2] == independent(groups,K)
            alt = [(o+i+1,tuple(x*(11**(i+4)) for x in row))
                   for i,(o,row) in enumerate(panels)]
            assert answer==core.calculate(alt,K+sum(range(1,len(rows)+1)))
            # Also compare unshifted and explicitly padded marginals and scores.
            _,raw = one.margins(rows,K)
            _,shift = one.margins([r for o,r in panels],K-sum(offsets))
            for (c0,s0),(c1,s1),o in zip(raw,shift,offsets):
                assert c0[o:]==c1 and s0[o:]==s1
            checked += 1
    big = 10**350+1
    plain = [(0,(big,1)),(0,(1,big)),(0,(1,3,1))]
    scaled = [(111+i,tuple(x*big**(i+1) for x in row)) for i,(o,row) in enumerate(plain)]
    for k in range(5):
        assert core.calculate(plain,k)==core.calculate(scaled,k+336)
    assert core.regions({0:19,1:1},{0:1,1:19})==(1,0)
    assert core.regions({0:95,1:4,2:1},{0:1,1:4,2:95})==(1,1)
    assert core.regions({0:9,1:1},{0:1,1:9})==(2,-1)
    assert core.calculate([(7,(1,1)),(0,(1,1))],8)[2] == ((0,0,0,1),)*3
    print('direct conditional cases',checked,'offset, skew, scale, ties, gap and overlap passed')


def measure(name,mode):
    u,l,results = core.calculate(*frame(name,mode=='uneven'))
    print(name,mode,u,l,core.passed(results))
    for row in results:
        print(*(format(float(x),'.13g') for x in row))
    print('reject common, wide',*(format(float(x),'.13g') for x in core.six(results)))
    print('miss common vs wide, miss wide vs common',
          float(1-core.six(results)[2]),float(1-core.six(results)[1]))


if __name__=='__main__':
    assert __debug__
    if sys.argv[1:]==['test']:
        test()
    else:
        name,mode=sys.argv[1:]
        assert mode in ('balanced','uneven') and name in one.CASES
        measure(name,mode)
