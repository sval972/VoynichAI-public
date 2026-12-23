"""Fixed conditional dispersion benchmark. Inventions and published constants only."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
from math import comb, gcd, prod
from pathlib import Path
import sys

CASES = {'ZL':(22,72,16,420,94,'42.840705',148),
         'IT':(253,20,26,1598,273,'132.778870',532)}
ARMS = [(1,16),(2,8)]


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


def layout(name):
    six,four,G,N,S,d,K = CASES[name]
    sizes = [6]*six+[4]*four
    assert len(sizes)==S and sum(sizes)==N
    assert round(F(N,4)+F(d))==K
    groups = [tuple((n,n//2,n//2) for n in sizes[i::G]) for i in range(G)]
    assert sum(map(len,groups))==S and all(groups)
    return groups,K


def stratum(n,y,q):
    assert 0<=y<=n and 0<=q<=n
    return tuple(comb(y,k)*comb(n-y,q-k) for k in range(min(y,q)+1))


def base(groups):
    return [polynomial(stratum(*s) for s in grp) for grp in groups]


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


def power(book,cells,K,arm,cut):
    tilted = [mix(row,arm) for row in book]
    den = polynomial(tilted)[K]
    missed = sum(joint(tilted,cells,K,cut).values())
    assert 0<=missed<=den
    return F(den-missed,den)


def benchmark(name):
    groups,K = layout(name)
    book = base(groups)
    den,cells = margins(book,K)
    null = joint(book,cells,K)
    assert sum(null.values())==den
    # Independent check using the individual conditional laws.
    assert sum(t*x for t,x in null.items())==sum(sum(x*t for x,t in zip(c,s)) for c,s in cells)
    cut,size,next_tail = cutoff(null)
    answer = [power(book,cells,K,arm,cut) for arm in ARMS]
    print(name,'invented shapes (#six,#four)',dict(Counter(
        (sum(x[0]==6 for x in g),sum(x[0]==4 for x in g)) for g in groups)))
    print('K, distinct statistics, first, last, reject from',K,len(null),min(null),max(null),cut)
    print('minimum p, size, next larger tail',float(F(null[max(null)],den)),float(size),float(next_tail))
    for arm,p in zip(ARMS,answer):
        assert 0 < p < 1
        print(arm,'power',float(p),'miss',float(1-p),'clears .80',5*p>=4)


def direct(grp,r):
    # Enumerate distinguished slots in full, fixing the first y to carry the cue.
    choices = [[sum(i<y for i in combo) for combo in combinations(range(n),q)]
               for n,y,q in grp]
    counts = Counter()
    for assignment in product(*choices):
        k = sum(assignment)
        counts[k] += F(r)**k
    return {k:v/sum(counts.values()) for k,v in counts.items()}


def enumerate_law(groups,arm):
    factors = []
    for group in groups:
        pieces = [direct(group,r) for r in arm]
        factors.append({k:sum(p[k] for p in pieces)/len(pieces) for k in pieces[0]})
    return {vec:prod(w[k] for w,k in zip(factors,vec)) for vec in product(*factors)}


def conditional(law,K):
    row = {v:p for v,p in law.items() if sum(v)==K}
    return {v:p/sum(row.values()) for v,p in row.items()}


def checks():
    a,b,c,d,e = (2,1,1),(4,2,2),(3,3,1),(3,2,2),(4,0,3)
    layouts = [((c,),(e,)),((a,),(b,),(c,d)),((a,b),(b,),(a,)),
               ((a,),(a,),(a,),(a,)),((b,b),(d,),(b,),(e,)),((d,d),(b,b),(c,a)),
               ((b,b),(b,b),(b,b)),((a,a,a),(a,a),(a,),(a,a))]
    cases = 0
    rejected = 0
    for groups in layouts:
        book = base(groups)
        reference = enumerate_law(groups,[1])
        laws = [enumerate_law(groups,[r]) for r in (F(1,3),2,7)]
        alternatives = [enumerate_law(groups,arm) for arm in ARMS]
        for K in sorted({sum(v) for v in reference}):
            actual = conditional(reference,K)
            assert all(conditional(law,K)==actual for law in laws)
            den,cells = margins(book,K)
            direct_points = dict.fromkeys(actual,0)
            for i,(counts,pts) in enumerate(cells):
                m = sum(v[i]*p for v,p in actual.items())
                var = sum((v[i]-m)**2*p for v,p in actual.items())
                for k,w in enumerate(counts):
                    assert F(w,den)==sum(p for v,p in actual.items() if v[i]==k)
                for v in actual:
                    direct_points[v] += min(16,(v[i]-m)**2//var) if var else 0
            tails = {t:sum(p for v,p in actual.items() if direct_points[v]>=t)
                     for t in set(direct_points.values())}
            reject = {v for v,t in direct_points.items() if tails[t]<=F(1,20)}
            null = joint(book,cells,K)
            cut,size,nxt = cutoff(null)
            assert sum(null.values())==den and set(tails)==set(null)
            assert all(F(sum(x for s,x in null.items() if s>=t),den)==p for t,p in tails.items())
            assert size == sum(actual[v] for v in reject) and size<=F(1,20)<nxt
            for arm,law in zip(ARMS,alternatives):
                alt = conditional(law,K)
                assert power(book,cells,K,arm,cut)==sum(alt[v] for v in reject)
            cases += 1
            rejected += bool(reject)
    # Equality at 1/20 counts, ties do not split.
    assert cutoff({0:19,1:1})[1]==F(1,20) and cutoff({0:18,1:2})[1]==0
    assert rejected
    print('direct conditional cases, with nonempty rejection region',cases,rejected)
    examples(a)


def examples(a):
    l,h = 1,16
    # Equal averaging after conditioning versus drawing the two multipliers iid first.
    exact = conditional(enumerate_law(((a,a),(a,)),(l,h)),1)
    naive = F()
    for x,y in product((l,h),repeat=2):
        p,q = direct((a,a),x),direct((a,),y)
        naive += p[0]*q[1]/(p[0]*q[1]+p[1]*q[0])/4
    assert exact[0,1]!=naive
    print('mixed before versus averaged after, P(0,1)',exact[0,1],naive)
    # Role-confounded group difference. Conditioning on K=1 gives 16:1.
    assert direct((a,),16)[1]*direct((a,),1)[0]==16*direct((a,),16)[0]*direct((a,),1)[1]
    # Exchange opposite role schedules in one group. K-vector law stays identical.
    def summed(r,s):
        return [sum(p*q for i,p in direct((a,),r).items()
                    for j,q in direct((a,),s).items() if i+j==k) for k in range(3)]
    left,right = summed(l,h),summed(h,l)
    assert left==right!=summed(l,l)
    pooled = {(i,j):p*q for i,p in enumerate(left) for j,q in enumerate(right)}
    assert conditional(pooled,1)==conditional(enumerate_law(((a,a),(a,a)),[1]),1)
    assert conditional(pooled,2)!=conditional(enumerate_law(((a,a),(a,a)),[1]),2)
    # Coupling two marginally fair switches can favor a balanced allocation or extremes.
    groups = ((a,a),(a,a))
    law = conditional(enumerate_law(groups,[1]),2)
    assert law=={(0,2):F(1,6),(1,1):F(2,3),(2,0):F(1,6)}
    extremes = {(0,2):F(1,2),(2,0):F(1,2)}
    assert conditional({v:p for v,p in law.items() if v[0]!=1},2)==extremes
    assert all(sum(x[i]*p for x,p in extremes.items())==1 for i in range(2))
    # A random shared multiplier still cancels, even though the draws are
    # marginally dependent before conditioning.
    low,high = [enumerate_law(groups,[r]) for r in (1,16)]
    assert conditional({v:low[v]+high[v] for v in low},2)==law
    # A constant total can also have exactly one statistic even with variable vectors.
    assert conditional(enumerate_law(((a,),(a,)),[1]),1)=={(0,1):F(1,2),(1,0):F(1,2)}


def main():
    kind, = sys.argv[1:]
    assert __debug__
    if kind=='check':
        checks()
    else:
        assert kind in CASES
        benchmark(kind)


if __name__=='__main__':
    main()
