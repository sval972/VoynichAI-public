"""Published margins and invented independent-sheet power only."""
from collections import Counter
from fractions import Fraction
from math import comb
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from locality_matched_power import law, power


def checks():
    # Each pair is (groups, sheets), before and after the stratum gate.
    owners = [((39,32),(35,29)), ((23,21),(20,18)),
              ((22,20),(19,17)), ((39,32),(35,29))]
    assert [[g-s for g,s in row] for row in owners] == [[7,6],[2,2],[2,2],[7,6]]
    p, both, q, clear = 872,1640,418,49
    outside = 1880
    assert p+both+q+clear == 2979 and q+clear == 467
    cap = q+clear-max(0,outside-both)
    assert cap == clear+min(q,both+q-outside) == 227
    assert all(20>2**n for n in range(5))
    # Published hand/variety/section marginals, before requiring either role.
    for cells, represented, bound in (
            ([18,3,1,1,4,3,1,1,4,0],34,15),
            ([23,3,1,1,5,3,1,1,6,1],43,18)):
        assert min(represented//2,sum(s//2 for s in cells))==bound
        assert sum(len(range(1,s,2)) for s in cells)==bound
    assert 3//2 == 1 and (3//2+5//2)==3 and 2**4 < 20 <= 2**5
    return cap


def alternate(max_cost):
    # Accumulate integer walks of half differences, then each sheet's
    # (positive, negative) counts, independently of the binomial-tail routine.
    result = {}
    walks = {(a,b):Counter({0:1}) for a in (4,17) for b in (4,17)}
    for k in range(1,max_cost//20+1):
        counts = Counter()
        for (a,b),old in walks.items():
            nxt = Counter()
            for d,v in old.items():
                for i,w in ((-1,(25-a)*b),(0,a*b+(25-a)*(25-b)),(1,a*(25-b))):
                    nxt[d+i] += v*w
            walks[a,b] = nxt
            for x,u in nxt.items():
                for y,v in nxt.items():
                    counts[(int(x*y>0),int(x*y<0))] += u*v
        denom = 4*25**(4*k)
        assert sum(counts.values()) == denom
        states = {(0,0):1}
        for n in range(1,25):
            if 4*n*k > max_cost:
                break
            added = Counter()
            for (i,j),w in states.items():
                for (u,v),d in counts.items():
                    added[i+u,j+v] += w*d
            states = added
            assert sum(states.values()) == denom**n
            mass = sum(w for (i,j),w in states.items()
                       if 20*sum(comb(i+j,t) for t in range(j+1)) <= (1<<(i+j)))
            if n >= 5:
                result[n,k] = Fraction(mass,denom**n)
            else:
                assert mass == 0
    return result


def main():
    cap = checks()
    goal = Fraction(4,5)
    upper = 4*24*8
    assert power(24,law(8)) >= goal
    laws = {k:law(k) for k in range(1,upper//20+1)}
    table = {(n,k):power(n,laws[k]) for n in range(5,25) for k in range(1,upper//(4*n)+1)}
    assert table == alternate(upper)
    cost = lambda a: 4*a[0]*a[1]
    cheap = {a:v for a,v in table.items() if cost(a)<=cap}
    argmax = max(cheap.values())
    minimum = min(cost(a) for a,v in table.items() if v>=goal)
    print("checked",len(table),"affordable",len(cheap),"analytic zeros",sum(cap//(4*n) for n in range(1,5)))
    for a,v in table.items():
        if (cost(a)<=cap and v==argmax) or (cost(a)==minimum and v>=goal):
            print(a, cost(a), f"{float(v):.12f}")
    print("best cheaper",f"{float(max(v for a,v in table.items() if cost(a)<minimum)):.12f}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit(1)
    main()
