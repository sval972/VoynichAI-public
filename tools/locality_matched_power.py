"""Invented independent sheets only. No external inputs or fitted parameters."""
from fractions import Fraction as F
from itertools import product
from math import comb, prod
from pathlib import Path
import sys
from collections import Counter

N = 24  # separate aggregate metadata ceiling, no sheet labels
RATES = F(4, 25), F(17, 25)


def half(p, q, k):
    def dist(r):
        return [comb(k, j)*r**j*(1-r)**(k-j) for j in range(k+1)]
    x, y = dist(p), dist(q)
    win = sum(x[i]*sum(y[:i]) for i in range(k+1))
    tie = sum(a*b for a,b in zip(x,y))
    return win, 1-win-tie


def law(k):
    pos = neg = F(0)
    for p, q in product(RATES,repeat=2):
        w,l = half(p,q,k)
        pos += (w*w+l*l)/4
        neg += w*l/2
    return pos, neg, 1-pos-neg


def cutoff(m):
    total = 0
    for r in range(m,-1,-1):
        total += comb(m,r)
        if total*20 > 2**m:
            return r+1
    raise ArithmeticError


def power(n, probs):
    a,b,t = probs
    assert a+b+t==1 and min(probs)>=0
    # m non-ties and j positive sheets, retaining ties in the outer probability.
    return sum((comb(n,m)*t**(n-m)*sum(
        comb(m,j)*a**j*b**(m-j) for j in range(cutoff(m),m+1))
        for m in range(n+1)), F(0))


def replay(k):
    # Independent integer random walk in count difference. Do not mix rates
    # until after combining both halves. Then propagate signed sheet tallies.
    weights = Counter()
    if k is None:
        weights.update({1:3,-1:1,0:0})
    else:
        for p,q in product((4,17),repeat=2):
            walk = Counter({0:1})
            steps = {1:p*(25-q), -1:(25-p)*q, 0:p*q+(25-p)*(25-q)}
            for _ in range(k):
                nxt = Counter()
                for d,x in walk.items():
                    for step,y in steps.items():
                        nxt[d+step] += x*y
                walk = nxt
            for x,a in walk.items():
                for y,b in walk.items():
                    weights[int(x*y>0)-int(x*y<0)] += a*b
    denom = sum(weights.values())
    dist = Counter({(0,0):1})
    for _ in range(N):
        updated = Counter()
        for (m,s),a in dist.items():
            for d,b in weights.items():
                updated[m+abs(d),s+d] += a*b
        dist = updated
    assert sum(dist.values()) == denom**N
    favorable = sum(a for (m,s),a in dist.items()
                    if 20*sum(comb(m,i) for i in range((m-s)//2+1))<=2**m)
    return F(favorable,denom**N)


def verify():
    sys.path.insert(0,str(Path(__file__).absolute().parent))
    import locality_four_site_power as single
    assert law(1)==(single.PLUS,single.MINUS,single.ZERO)
    assert power(N,law(1))==single.power(N,[single.conditional(m) for m in range(N+1)])[0]
    # Independent enumeration of each site's value and the two shared rates.
    for k in (1,2):
        weights = [F(0)]*3
        for bits in product((0,1),repeat=4*k):
            a,b,c,d = [sum(bits[i:i+k]) for i in range(0,4*k,k)]
            s = (a-b)*(c-d)
            for p,q in product(RATES,repeat=2):
                rates = ((p,)*k+(q,)*k)*2
                weights[0 if s>0 else 1 if s<0 else 2] += prod(
                    r if v else 1-r for v,r in zip(bits,rates))/4
        assert tuple(weights)==law(k)
    # Enumerate whole-half orientation flips, including all zero differences.
    for n in range(7):
        for probs in (law(1),law(2),(F(3,4),F(1,4),F(0))):
            exact = F(0)
            for seq in product((1,-1,0),repeat=n):
                obs = sum(seq)
                tail = sum(sum(a*b for a,b in zip(seq,flip)) >= obs
                           for flip in product((1,-1),repeat=n))
                accept = 20*tail <= 2**n
                assert accept == (seq.count(1)>=cutoff(n-seq.count(0)))
                if accept:
                    exact += prod(probs[(1,-1,0).index(v)] for v in seq)
            assert exact==power(n,probs)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit(1)
    verify()
    for k in (1,2,4,8,16,None):
        probs = law(k) if k else (F(3,4),F(1,4),F(0))
        val = power(N,probs)
        assert val == replay(k)
        print(k or "limit",*(f"{float(v):.9f}" for v in (*probs,val)))
    print("limit cutoff",cutoff(N),"power",power(N,(F(3,4),F(1,4),F(0))))
