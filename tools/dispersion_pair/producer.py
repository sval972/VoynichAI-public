"""Integer products and exact polynomial division. No I/O."""
from fractions import Fraction as F
from math import gcd
from functools import lru_cache

def multiply(a,b):
    c = [0]*(len(a)+len(b)-1)
    for i,v in enumerate(a):
        if v:
            for j,w in enumerate(b):
                c[i+j] += v*w
    return tuple(c)


def polynomial(rows):
    out = (1,)
    for p in rows:
        out = multiply(out,p)
    return out


def quotient(poly, factor):
    # Divide from the high end. Leading zeros for forced lower overlap are OK.
    rem = list(poly)
    out = [0]*(len(poly)-len(factor)+1)
    for i in reversed(range(len(out))):
        a,r = divmod(rem[i+len(factor)-1],factor[-1])
        assert not r and a>=0
        out[i] = a
        for j,x in enumerate(factor):
            rem[i+j] -= x*a
    assert not any(rem)
    return tuple(out)


def margins(book,K):
    all_weights = polynomial(book)
    total = all_weights[K]
    assert total>0
    @lru_cache(None)
    def one(row):
        others = quotient(all_weights,row)
        counts = tuple(w*others[K-k] if 0<=K-k<len(others) else 0
                       for k,w in enumerate(row))
        assert sum(counts)==total
        first = sum(k*x for k,x in enumerate(counts))
        second = sum(k*k*x for k,x in enumerate(counts))
        var = total*second-first*first
        assert var>=0
        points = tuple(min(16,(k*total-first)**2//var) if var else 0
                       for k in range(len(row)))
        return counts,points
    cells = [one(row) for row in book]
    assert sum(sum(k*x for k,x in enumerate(c)) for c,p in cells)==K*total
    return total,cells


def mix(row,arm):
    low,high = arm
    a = [val*low**i for i,val in enumerate(row)]
    b = [val*high**i for i,val in enumerate(row)]
    u,v = sum(a),sum(b)
    out = [x*v+y*u for x,y in zip(a,b)]
    scale = gcd(*out)
    assert sum(out)==2*u*v
    return tuple(x//scale for x in out)


def joint(book,cells,K,limit=None):
    # For the benchmark compute in deficits from the maximum, keeping the
    # smaller total coordinate. A truncated run retains only statistic < limit.
    mx = sum(len(p)-1 for p in book)
    reverse = 2*K>mx
    goal = mx-K if reverse else K
    end = 16*len(book)+1 if limit is None else limit
    assert end>0
    acc = {0:[1]}
    remaining = mx
    for row,(feasible,score) in zip(book,cells,strict=True):
        span = len(row)-1
        remaining -= span
        terms = [(span-i if reverse else i, t, w)
                 for i,(w,t,f) in enumerate(zip(row,score,feasible,strict=True))
                 if w and f and t<end]
        nxt = {}
        for old,series in acc.items():
            nonzero = [(i,a) for i,a in enumerate(series) if a]
            for j,t,w in terms:
                k = old+j
                if k>goal or k+remaining<goal:
                    continue
                c = nxt.get(k)
                if c is None:
                    c = nxt[k] = [0]*min(end,len(series)+16)
                last = len(c)-t
                for i,a in nonzero:
                    if i>=last:
                        break
                    c[i+t] += a*w
        acc = nxt
    return {i:x for i,x in enumerate(acc.get(goal,())) if x}


def cutoff(null):
    den = sum(null.values())
    tail = 0
    cut = max(null)+1
    for s in sorted(null,reverse=True):
        if 20*(tail+null[s])>den:
            return cut,F(tail,den),F(tail+null[s],den)
        cut,tail = s,tail+null[s]
    raise AssertionError



def produce(panels,total):
    # Preserve occurrence-to-factor correspondence, even for repeated rows.
    variable = [(o,w,x) for o,w,x in panels if len(w)>1]
    K = total-sum(o for o,w,x in panels)
    book = tuple(tuple(t//gcd(*w) for t in w) for o,w,x in variable)
    den,cells = margins(book,K)
    support = tuple({i+o:(F(n,den),s) for i,(n,s) in enumerate(zip(freq,pts)) if n}
                    for (o,w,x),(freq,pts) in zip(variable,cells,strict=True))
    J = sum(d[x][1] for d,(o,w,x) in zip(support,variable,strict=True))
    laws = []
    for arm in (None,(1,16),(2,8)):
        factors = book if not arm else tuple(mix(r,arm) for r in book)
        mass = joint(factors,cells,K)
        z = polynomial(factors)[K]
        assert sum(mass.values())==z and mass[J]>0
        laws.append({j:F(n,z) for j,n in mass.items()})
    assert sum(j*p for j,p in laws[0].items())==sum(p*s for d in support for p,s in d.values())
    tails = (sum(p for j,p in laws[0].items() if j>=J),
             sum(p for j,p in laws[1].items() if j<=J))
    return support,tuple(laws),J,tails,tuple(20*x<=1 for x in tails)
