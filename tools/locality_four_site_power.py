"""Exact arithmetic, no inputs. Independent two-paragraph sheets."""
from fractions import Fraction as F
from itertools import product
from math import comb, prod, lcm

LO, HI = F(4,25), F(17,25)
AA = (LO**2+HI**2)/2
BB = ((1-LO)**2+(1-HI)**2)/2
AB = (LO*(1-LO)+HI*(1-HI))/2
PLUS, MINUS = 2*AA*BB, 2*AB**2
ZERO = 1-PLUS-MINUS
DEN = lcm(PLUS.denominator, MINUS.denominator, ZERO.denominator)
P, M, Z = [int(v*DEN) for v in (PLUS, MINUS, ZERO)]


def conditional(m):
    # Unconditional mass weights per m specified active sheets, omitting ties.
    full, remaining = 0, 2**m
    for k in range(m,-1,-1):
        ways = comb(m,k)
        unit = P**k * M**(m-k)
        if remaining < 20*ways:
            return full, F(remaining*unit,20)
        full += ways*unit
        remaining -= 20*ways
    raise ArithmeticError


def power(n, table):
    w = [comb(n,m)*Z**(n-m) for m in range(n+1)]
    total = sum(a*table[m][0] for m,a in enumerate(w))
    extra = sum(a*table[m][1] for m,a in enumerate(w))
    return F(total,DEN**n), F(total+extra,DEN**n)


def tiny(table):
    # Independent direct draws and all four within-column permutation pairs.
    laws = {}
    for x,y,z,t in product((0,1),repeat=4):
        mass = sum(prod(r if b else 1-r for r,b in zip((p,p,q,q),(x,y,z,t)))
                   for p,q in product((LO,HI),repeat=2))/4
        def score(a,b,c,d):
            return ((a==b)+(c==d)-(a==d)-(c==b))//2
        s = score(x,y,z,t)
        orbit = tuple(sorted(score(a,b,c,d) for a,c in [(x,z),(z,x)]
                             for b,d in [(y,t),(t,y)]))
        laws[s,orbit] = laws.get((s,orbit),0)+mass
    assert sum(laws.values()) == 1
    assert {s:p for (s,_),p in laws.items()} == {1:PLUS, -1:MINUS, 0:ZERO}
    for n in range(7):
        values = {}
        answer = [F(), F()]
        for sequence in product(laws,repeat=n):
            total = sum(s for s,_ in sequence)
            orbits = tuple(sorted(o for _,o in sequence))
            if orbits not in values:
                values[orbits] = [sum(draw) for draw in product(*orbits)]
            scores = values[orbits]
            greater = sum(s>total for s in scores)
            equal = scores.count(total)
            freq = prod(laws[k] for k in sequence)
            answer[0] += freq*(20*(greater+equal) <= len(scores))
            answer[1] += freq*max(0,min(1,F(len(scores)-20*greater,20*equal)))
        assert tuple(answer) == power(n,table)


def main():
    assert __debug__ and PLUS-MINUS == F(1352,10000) and P+M+Z==DEN
    table = [conditional(m) for m in range(301)]
    tiny(table)
    print("plus minus zero positive|active",PLUS,MINUS,ZERO,PLUS/(PLUS+MINUS))
    first = [None,None]
    for n in range(301):
        pair = power(n,table)
        if n in (12,24,48):
            print(n, *(f"{float(p):.10f}" for p in pair))
        for j,p in enumerate(pair):
            if first[j] is None and 5*p >= 4:
                first[j] = n
        if all(first) and n>=48:
            break
    for j,n in enumerate(first):
        assert n
        print(("inclusive","randomized")[j], n, "previous and first",
              *(f"{float(power(k,table)[j]):.10f}" for k in (n-1,n)))


if __name__=="__main__":
    main()
