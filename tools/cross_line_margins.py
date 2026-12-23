"""Published scalar arithmetic only. No input files or study imports."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from math import comb
import sys

LINES = (31,44,39,54,58)
N = (280,388,315,467,574)
PRIVATE = (74,170,126,131,164)
W,B = 2560,6587


def minimum(n,l):
    q,r = divmod(n,l)
    return (l-r)*comb(q,2)+r*comb(q+1,2)


def capacities(ns):
    same = sum(comb(n,2) for n in ns)
    floor = sum(minimum(n,l) for n,l in zip(ns,LINES,strict=True))
    return same,floor,same-floor,comb(sum(ns),2)-same


def alternate(ns):
    # Number of pairs in different lines via all cross-products of balanced lines.
    between = 0
    for n,l in zip(ns,LINES,strict=True):
        q,r = divmod(n,l)
        between += comb(l,2)*q*q + (l-1)*q*r + comb(r,2)
    across = sum(u*v for u,v in combinations(ns,2))
    return between,across


def threshold(d,a):
    # First integer removal making the conservative comparison non-strict.
    first = W-(B*d//a)
    assert (W-first)*a <= B*d < (W-first+1)*a
    return first


def reduced():
    # All five constraints r_i <= PRIVATE_i are slack even at 37.
    assert min(PRIVATE)>37 and sum(PRIVATE)-37==628
    base = tuple(n-p for n,p in zip(N,PRIVATE))
    count = 0
    peaks = [None]*4
    lo,hi = W,0
    for cuts in combinations(range(41),4):
        r = tuple(y-x-1 for x,y in zip((-1,)+cuts,cuts+(41,)))
        ns = tuple(x+y for x,y in zip(base,r))
        assert sum(ns)==1396
        same,floor,d,a = capacities(ns)
        assert (d,a)==alternate(ns)
        k = threshold(d,a)
        lo,hi = min(lo,k),max(hi,k)
        for i,x in enumerate((same,floor,d,a)):
            if not peaks[i]:
                peaks[i] = x,x
            else:
                l,h = peaks[i]
                peaks[i] = min(l,x),max(h,x)
        count += 1
    assert count==comb(41,4)
    # Independent convexity check. D has nondecreasing increments n-floor(n/l).
    vertices = [alternate(tuple(n+37*(i==j) for i,n in enumerate(base))) for j in range(5)]
    largest = max(d for d,a in vertices)
    smallest = min(a for d,a in vertices)
    assert (largest,smallest) in vertices and (largest,smallest)==(peaks[2][1],peaks[3][0])
    assert threshold(largest,smallest)==lo
    return count,peaks,lo,hi


def example_test():
    for n in range(9):
        for l in range(1,5):
            values = (sum(comb(x,2) for x in xs) for xs in product(range(n+1),repeat=l) if sum(xs)==n)
            assert min(values)==minimum(n,l)
    # Both sheets have two lines. Include empty lines after removing singleton types.
    flips = 0
    for tokens in product(range(3),repeat=7):
        loc = [0,0,1,1,2,2,3]
        f = Counter(tokens)
        def recount(keep):
            items = [(i,x) for i,x in zip(loc,tokens) if keep(x)]
            lengths = Counter(i for i,x in items)
            pairs = Counter()
            for (i,x),(j,y) in combinations(items,2):
                role = 0 if i==j else 1 if i//2==j//2 else 2
                pairs[role,x==y] += 1
            eq = [pairs[r,True] for r in range(3)]
            possible = [pairs[r,True]+pairs[r,False] for r in range(3)]
            ns = [lengths[i]+lengths[i+1] for i in (0,2)]
            assert possible[0]>=sum(minimum(n,2) for n in ns)
            assert possible[1]<=sum(comb(n,2)-minimum(n,2) for n in ns)
            assert possible[2]==ns[0]*ns[1]
            return eq, possible
        eq,p = recount(lambda x:True)
        assert eq==recount(lambda x:f[x]>1)[0]
        flips += ((eq[0]+eq[1])*p[2]>eq[2]*(p[0]+p[1]) and eq[1]*p[2]<=eq[2]*p[1])
    assert flips>0
    print("balance and 2187 inventories passed; strict advantage lost",flips)


def report(cap):
    same,floor,d,a = capacities(N)
    assert same==436855 and a==1610421 and (d,a)==alternate(N)
    count,peaks,lo,hi = reduced()
    print("full same/minimal-line/different-line/across",same,floor,d,a)
    print("reduced allocations and ranges",count,peaks,"first non-strict range",lo,hi)
    for label,den,cross in (("full",d,a),("reduced",peaks[2][1],peaks[3][0])):
        first = threshold(den,cross)
        print(label,"first non-strict",first,"real break",W-F(B*den,cross))
        if cap is not None:
            lower = F(max(0,W-cap),den)
            upper = F(B,cross)
            print("rates per 1000",float(lower*1000),float(upper*1000),
                  "ratio",float(lower/upper),"first minus cap",first-cap)


if __name__=="__main__" and __debug__:
    example_test()
    report(int(sys.argv[1]) if len(sys.argv)==2 else None)
