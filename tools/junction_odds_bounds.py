"""Retrospective algebra on two printed TRAIN summaries. No data or file I/O."""
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, product
from math import comb


def unit_log(x):
    # log x = 2 atanh((x-1)/(x+1)), positive series with geometric tail
    assert 1 <= x <= 2
    u = (x-1)/(x+1)
    z = 2*sum(u**j/j for j in range(1,42,2))
    return z,z+2*u**43/(43*(1-u*u))


L,U = unit_log(Q(2))
R,S = unit_log(Q(3,2))
assert 0 < R < S < L < U < 1


@lru_cache(None)
def log_bounds(x):
    assert x>0
    k = x.numerator.bit_length()-x.denominator.bit_length()
    if x<Q(2)**k:
        k-=1
    a,b = unit_log(x/Q(2)**k)
    return a+min(k*L,k*U),b+max(k*L,k*U)


def exp_upper(log_hi):
    if log_hi>=0:
        return Q(1)
    # A partial sum of exp(-log_hi) from below. Round log upward first.
    v = Q((-log_hi*10**16)//1,10**16)
    total = term = Q(1)
    for j in range(1,97):
        term *= v/j
        total += term
    return 1/total


def up(number, digits):
    scale=10**digits
    return Q(-((-number*scale)//1),scale)


def printed(d,b):
    # Covers six-place rounding or truncation, with slack for floating logs.
    err=Q(2,10**6)
    d,b=Q(d),Q(b)
    assert d-err>b+err>0
    h=(d-b+2*err)*U
    c=h/(1-U)
    logp=c*(1-R)-(d-err)*R
    prob=exp_upper(logp)
    return up(c,6),up(logp,6),up(prob,12)


def assignments(n,y,k):
    return {frozenset(s):sum(i<y for i in s) for s in combinations(range(n),k)}


def edge_check(n,y,k,space):
    # Directed moves are enumerated literally, including all reverse degrees.
    indeg=Counter()
    for s,x in space.items():
        edges=[s.difference([i]).union([j]) for i in s if i>=y
               for j in range(y) if j not in s]
        assert len(set(edges))==len(edges)==(k-x)*(y-x)
        for t in edges:
            assert space[t]==x+1
            indeg[t]+=1
    assert all(indeg[s]==x*(n-y-k+x) for s,x in space.items())


def check(count):
    # Enumerated masses, no roots or Bernoulli factorization used here.
    total=sum(count.values())
    m=Q(sum(x*n for x,n in count.items()),total)
    def moment(r):
        return Q(sum(r**x*n for x,n in count.items()),total)
    a,b=moment(2),moment(3)
    mu=Q(sum(x*2**x*n for x,n in count.items()),total)/a
    if len(count)==1:
        assert mu==m and a==Q(2)**int(m) and b==Q(3)**int(m)
        return 1
    h_lo,h_hi=log_bounds(a)
    c_lo=(h_lo-m*U)/(1-L)
    jump_hi=log_bounds(b/a)[1]-m*R
    assert 0 < mu-m <= c_lo and jump_hi<=c_lo*(1-S)
    for x in count:
        # Exact likelihood on the event X=x vs uniform, and exact inclusive tail.
        lr=Q(2**x)/a
        assert Q(2**x*count[x],total)/a == lr*Q(count[x],total)
        tail=Q(sum(n*2**j for j,n in count.items() if j>=x),total)/a
        markov=(b/a)/Q(3,2)**x
        assert tail<=markov
        assert log_bounds(markov)[1] <= c_lo*(1-S)-(x-m)*(S if x>=m else R)
        # Pointwise d and b identity, allowing only numerical interval error.
        dlo,dhi=log_bounds(lr)
        assert min(x*L,x*U)-h_hi<=dhi and max(x*L,x*U)-h_lo>=dlo
    return len(count)


def dependent():
    # Enumerate small joint laws on two or three binary strata, including zeros.
    tests=0
    for length in (2,3):
        states=list(product((0,1),repeat=length))
        for weights in product(range(5 if length==2 else 3),repeat=len(states)):
            total=sum(weights)
            if not total:
                continue
            d=dict(zip(states,weights))
            if any(2*d[s]<d[s[:i]+(1,)+s[i+1:]]
                   for s in d for i in range(length) if not s[i]):
                continue
            for size in range(length):
                for prefix in product((0,1),repeat=size):
                    mass=[sum(w for s,w in d.items() if s[:size]==prefix and s[size]==bit)
                          for bit in (0,1)]
                    assert mass[1]<=2*mass[0]
            for k in range(length+1):
                assert Q(sum(w for s,w in d.items() if sum(s)>=k),total)<=Q(
                    sum(2**sum(s) for s in d if sum(s)>=k),3**length)
            tests+=1
    return tests


def uneven():
    # Dependent strata, nonuniform within a layer, zero weights possible.
    # Start with the tilted product, penalize a shared event involving two
    # specific y positions. Every upward edge still satisfies the bound.
    a,b=assignments(5,2,3),assignments(6,4,2)
    def law(s,t):
        return 2**(a[s]+b[t])
    def verify(w):
        for s,t in product(a,b):
            for space,item,other,flip in ((a,s,t,False),(b,t,s,True)):
                for u in space:
                    if len(item-u)==1 and space[u]==space[item]+1:
                        assert (w(other,u) if flip else w(u,other))<=2*w(s,t)
        def tail(model,k):
            return Q(sum(model(s,t) for s,t in product(a,b) if a[s]+b[t]>=k),
                     sum(model(s,t) for s,t in product(a,b)))
        assert all(tail(w,k)<=tail(law,k) for k in range(6))
    verify(lambda s,t: law(s,t)*(0 not in s or 0 not in t))
    verify(lambda s,t: law(s,t)*(1+(0 not in s or 0 not in t)))


def tests():
    strata=atoms=0
    for n in range(9):
        for y,k in product(range(n+1),repeat=2):
            s=assignments(n,y,k)
            edge_check(n,y,k,s)
            mass=Counter(s.values())
            assert mass==Counter({x:comb(y,x)*comb(n-y,k-x)
                                  for x in range(max(0,k+y-n),min(y,k)+1)})
            atoms+=check(mass)
            strata+=1
    for args in ((19,1,2),(19,18,17),(21,20,1),(24,1,23)):
        s=assignments(*args)
        edge_check(*args,s)
        atoms+=check(Counter(s.values()))
        strata+=1
    multi=Counter(map(sum,product(*(assignments(*a).values() for a in
                                   [(5,2,2),(3,1,2),(6,4,3),(3,3,2)]))))
    atoms+=check(multi)
    # Simultaneous equal-margin binary strata, one shared draw.
    n=60
    cap=n*(S-Q(1,2)*L)/(1-U)
    upper=exp_upper(cap*(1-R)-n*R/2)
    assert Q(2,3)**n<upper<Q(1,100)
    assert Q(7,5)**2<2 and Q(7,12)>upper
    uneven()
    print("margins, mixed, thresholds, valid joint laws",strata,1,atoms,dependent())
    print("60-stratum formal cap",up(upper,8))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit(1)
    tests()
    for name,d,b in [("ZL","42.840705","33.943611"),("IT","132.778870","102.495824")]:
        c,logp,prob=printed(d,b)
        assert prob<Q(1,100)
        print(name,"upper millionths for C and log bound",int(c*10**6),int(logp*10**6),
              "probability upper trillionths",int(prob*10**12))
