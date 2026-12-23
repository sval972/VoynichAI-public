"""Independent checks for aggregate transitions and group capacities."""
import sys
from pathlib import Path
from itertools import product,combinations
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
import profile_groups as g


def possibilities(tt,vv,tv,t,v):
    # (TRAIN groups left, VAL groups left, TRAIN sheets, VAL sheets, shared).
    totals={(0,)*5}
    for n,changes in [(tt,[(0,0),(1,0),(2,0)]),(vv,[(0,0),(0,1),(0,2)]),
                      (tv,[(0,0),(0,1),(1,0),(1,1)]),(t,[(0,0),(1,0)]),(v,[(0,0),(0,1)])]:
        for _ in range(n):
            totals={(a+x,b+y,c+bool(x),d+bool(y),e+bool(x*y))
                    for a,b,c,d,e in totals for x,y in changes}
    return totals


def tests():
    # Every real two-group sheet loss transition removes <=2 pairs in total.
    # Enumerate counts of lost groups by sheet type instead of loss-case variables.
    outcomes=set()
    for dt,dv,dm in product(range(3),repeat=3):
        if dt+dv+dm!=2:
            continue
        for l in range(dt+1):
            for r in range(dv+1):
                for n in range(dm+1):
                    for j in range(dm+1-n):
                        for ss in range(6):
                            vv=5-l-r-n-ss
                            if vv<0:
                                continue
                            outcomes.add((9-dt,2-dv,15-dm,14-ss+dt-l+j,8-vv+dv-r+dm-n-j))
    got=set()
    for (a,b,c,d,e,f,k,h,i),z in g.flow():
        x,y,u,v,m=z
        got.add((47-x-u,27-y-v,m,2*u-47+x-m,2*v-27+y-m))
    assert got==outcomes
    for tt,vv,tv,t,v in product(range(2),repeat=5):
        # Treat the synthetic single T group as a possible combined group.
        choices=[(2,0)]*tt+[(0,2)]*vv+[(1,1)]*tv+[(1,0)]*t+[(0,1)]*v
        masks=[[(i,j) for i in range(x+1) for j in range(y+1)] for x,y in choices]
        expected=set()
        for selection in product(*masks):
            expected.add(tuple(sum(row) for row in zip(*[(i,j,i>0,j>0,i*j>0)
                                for i,j in selection])) if selection else (0,)*5)
        assert expected==possibilities(tt,vv,tv,t,v)
    assert (1,1,1,1,0) not in possibilities(0,0,1,0,0)
    assert (1,0,1,0,0) in possibilities(1,0,0,0,0)
    assert (0,)*5 in possibilities(1,0,1,1,1)
    # Brute synthetic two-group cells including unequal panel counts.
    for n in range(1,8):
        expected={(0,0,0,0)}
        for bits in product(range(2),repeat=n):
            if len(set(bits))==1:
                continue
            pairs={(i,j) for i,j in combinations(range(n),2) if bits[i]!=bits[j]}
            cap=max(k for k in range(n//2+1) if any(
                len(set(z for e in pick for z in e))==2*k for pick in combinations(pairs,k)))
            expected.add((1,len(pairs),cap,0))
        assert g.joint([(n,1,False)])==expected
    # Independent pooled generating polynomial, mark the single ambiguous unlike pair.
    r=set()
    for d,b,c,x,y in product(range(2),range(2),range(8),range(8),range(3)):
        # T: d mixed size-two, b size-three, c uneven size-four, x balanced size-four
        rest=7-d-b-c-x
        if not 0<=rest<=9 or c+x>8:
            continue
        for z in range(3-y):
            # V y uneven four, z balanced four, rest size two
            r.add((64+rest+d+2*b+3*c+4*x+3*y+4*z+2-y-z,39+x+z,2+d))
    assert r==g.pairs()
    assert g.joint([(2,1,True),(3,1,False)])==g.joint([(3,1,False),(2,1,True)])
    assert (0,0,0,0) in g.joint([])
    # A within-group section difference can coexist with one attributable group.
    assert (0,0,0,0) in g.joint([(2,1,True)])
    assert 2*67!=138 and 2*26!=51
    # Independently bound gathering coverage on just type counts.
    counts,cap=g.verify()
    assert sum(n for (shared,_,_),n in counts.items() if shared)==8
    for j,need in ((1,7),(2,2)):
        assert sum(k[j]*n for k,n in counts.items() if k[0])>=need
    assert sum(n for (shared,t,v),n in counts.items() if not shared and t)>=(13-8)
    assert cap==list(range(8,14))
    print(len(outcomes),'end count states;',len(r),'joint pair/packing/difference states; controls passed')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('checks required')
    tests()
