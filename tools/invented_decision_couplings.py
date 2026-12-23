"""Four flag categories, arbitrary dependence. No file, input or observation interface."""
from fractions import Fraction as F
from itertools import combinations_with_replacement, permutations
from collections import defaultdict


def capacity(a,b,allow):
    # Min cut in the bipartite capacity network. Row / column masses need not match.
    return min(sum(x for i,x in enumerate(a) if not mask>>i&1)+
               sum(x for j,x in enumerate(b) if any(mask>>i&1 and allow(i,j) for i in range(4)))
               for mask in range(16))


def bounds(a,b,d,f):
    # Only the sign-qualified parts of the two measures. Both signs hold on mass d.
    s,t = sum(a),sum(b)
    if not (len(a)==len(b)==4 and min(*a,*b)>=0 and max(s,t)<=1 and
            0<d<=min(s,t) and d>=s+t-1):
        raise ValueError
    hi = capacity(a,b,f)
    no = capacity(a,b,lambda i,j:not f(i,j))
    return max(0,1-no/d),min(1,hi/d)


def single(s,t,u,v,d):
    if not (0<=u<=s<=1 and 0<=v<=t<=1 and d>0 and s+t-1<=d<=min(s,t)):
        raise ValueError
    return max(0,d-(s-u)-(t-v))/d,min(d,u,v)/d


def possible(a,b):
    # a,b contain positive-probability categories within each support.
    return {i&j for i in a for j in b}


def verify():
    count = 0
    for n in range(1,5):
        # Labels 0-3 give own signs and flags. Label 4 = fails own sign.
        for x in combinations_with_replacement(range(5),n):
            a = [F(x.count(i),n) for i in range(4)]
            for y in combinations_with_replacement(range(5),n):
                b = [F(y.count(i),n) for i in range(4)]
                samples = defaultdict(list)
                for z in set(permutations(y)):
                    meet = [i&j for i,j in zip(x,z) if max(i,j)<4]
                    if meet:
                        samples[F(len(meet),n)].append(meet)
                assert set(samples)=={F(i,n) for i in range(1,n+1)
                                      if sum(a)+sum(b)-1<=F(i,n)<=min(sum(a),sum(b))}
                for d,examples in samples.items():
                    for bit in (1,2,0):
                        def f(i,j):
                            return bool(i&j&bit) if bit else not i&j
                        rates = [F(sum(f(k,k) for k in e),len(e)) for e in examples]
                        result = bounds(a,b,d,f)
                        assert result==(min(rates),max(rates))
                        if bit:
                            u,v = (sum(p for i,p in enumerate(m) if i&bit) for m in (a,b))
                            assert result==single(sum(a),sum(b),u,v,d)
                    count += 1
    try:
        single(F(1,2),F(1,2),0,0,0)
    except ValueError:
        pass
    else:
        raise AssertionError
    assert possible({0,1,2},{1,2,3})=={0,1,2}
    assert possible({1},{0,2})=={0}
    # Check both a full coupling and a selected overlap.
    a,b = (F(1,2),F(1,4),F(1,4),0),(0,F(1,4),F(1,4),F(1,2))
    assert bounds(a,b,F(1),lambda i,j:not i&j)==(F(1,2),1)
    # Partial overlap: both separate lower bounds zero, union forced.
    a,b = (0,F(1,4),F(1,4),0),(0,0,0,F(1,2))
    assert single(sum(a),sum(b),a[1],b[3],F(1,4))==(0,1)
    assert bounds(a,b,F(1,4),lambda i,j:not i&j)==(0,0)
    # Both signs can be arbitrarily rare together.
    for d in (F(1,4),F(1,10**9)):
        assert single(F(1,2),F(1,2),F(1,4),F(1,4),d)==(0,1)
    print("positive fixed-overlap cases",count)


if __name__=="__main__":
    assert __debug__
    verify()
