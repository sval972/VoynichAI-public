"""No data input. Exact power envelope and checks on published scalar constraints."""
from fractions import Fraction as F
from math import comb
from itertools import product
from functools import lru_cache

D = 1 << 40


@lru_cache(None)
def choose(n):
    return tuple(comb(n, i) for i in range(n + 1))


def tail(n, k, a, b):
    # Binomial mass at k and above, successes : failures = a : b.
    c = choose(n)
    s, h = 1, 1
    for i in range(n-1, k-1, -1):
        h *= b
        s = a*s + h*c[i]
    return s*a**k


def bracket(n, k, den):
    lo, hi = 0, D
    while hi-lo > 1:
        mid = (lo+hi)//2
        if den*tail(n, k, mid, D-mid) <= D**n:
            lo = mid
        else:
            hi = mid
    assert den*tail(n,k,lo,D-lo) <= D**n < den*tail(n,k,hi,D-hi)
    return tuple(F(tail(n,k,2*a,D-a),(D+a)**n) for a in (lo,hi)) + (k,lo)


def reverse(n, k, den):
    # Invert .8 instead. Sum failures of the upper-tail decision via
    # integration of k*C(n,k)*p^(k-1)*(1-p)^(n-k) in the failure coordinate.
    d = 10**9
    j = n-k+1
    coefficients = [(-1)**h * comb(n,j+h)*comb(j+h-1,j-1) for h in range(k)]
    def small_failure(a, b):
        v = coefficients[-1]
        f = 1
        for u in reversed(coefficients[:-1]):
            f *= a+b
            v = v*b + f*u
        return v*b**j
    l, h = 0, d
    while h-l>1:
        a = (l+h)//2
        if 5*small_failure(a, d-a) <= d**n:
            h = a
        else:
            l = a
    # A success with tilted probability h/d requires untilted probability h/(2d-h).
    def affordable(a):
        return den*small_failure(a,2*(d-a)) >= (den-1)*(2*d-a)**n
    assert affordable(h) or not affordable(l)
    return affordable(h)


def envelope(n, den):
    r = [bracket(n,k,den) for k in range(1,n+1)]
    a,b,k,x = max(r)
    assert a>max(y for _,y,j,_ in r if j!=k)
    assert all(y<F(4,5) or z>=F(4,5) for z,y,_,_ in r)
    if n in (83,84,173,174):
        assert [j for z,_,j,_ in r if z>=F(4,5)] == [
            j for j in range(1,n+1) if reverse(n,j,den)]
    print(den,n,k,x,'power x 1e9',int(10**9*a),-(-10**9*b//1),
          'qualifying thresholds',[j for z,_,j,_ in r if z>=F(4,5)])
    return a>=F(4,5)


def zl_check():
    # Natural logarithm. Bound through the first two series terms in 1-p.
    lower = sum(F(2,(2*i+1)*3**(2*i+1)) for i in range(6))
    upper = lower + F(9,4*13*3**13)
    assert F(693,1000)<lower<upper<F(693148,10**6)
    assert (F('42.840707')-F('33.943609'))*upper < F('6.168')
    checks = 0
    for n in range(2,421-2*93):
        for w in range(1,n//2+1):
            # V >= (w*(n-w))^2 / (n^2*(n-1)).
            # |third central moment|/V <= skew.
            skew = F((n-2*w)**2,n*(n-2)) if n>2 else F(0)
            v = F((w*(n-w))**2,n*n*(n-1))
            assert (193+34*(1-skew))*v >= 26*w+23-6*(n-2*w)
            checks += 1
    assert (38*172+23*94-6*420)==6178
    print('ZL (n,w) checks',checks,'W <= 171')


def direct():
    for n in range(2,13):
        for m,y in product(range(1,n),repeat=2):
            weights=[comb(y,j)*comb(n-y,m-j) for j in range(min(m,y)+1)]
            d=sum(weights)
            mean=F(m*y,n)
            w=min(m,y,n-m,n-y)
            v,t=(sum(g*(j-mean)**e for j,g in enumerate(weights))/d for e in (2,3))
            assert v==F(m*(n-m)*y*(n-y),n*n*(n-1))
            assert t==(v*F((n-2*m)*(n-2*y),n*(n-2)) if n>2 else 0)
            # Direct log2 moment test. log 2 > .693. Round the natural-log
            # linear bound up in bits by using the smaller denominator.
            rhs=26*w+23-6*(n-2*w)
            assert rhs>0 or n>=10
            if rhs>0:
                e=mean+F(rhs,693)
                u=sum(g*(2**j) for j,g in enumerate(weights))
                assert u**e.denominator >= d**e.denominator * 2**e.numerator
    for n in range(1,10):
        for k in range(1,n+1):
            for a,b in ((0,1),(1,0),(1,2),(4,3)):
                assert tail(n,k,a,b)==sum(a**sum(v)*b**(n-sum(v))
                                        for v in product((0,1),repeat=n) if sum(v)>=k)


if __name__=='__main__':
    assert __debug__
    direct()
    zl_check()
    for den,n in ((100,84),(10000,174)):
        assert not envelope(n-1,den)
        assert envelope(n,den)
    assert not envelope(78,100)
    assert not envelope(171,10000)
