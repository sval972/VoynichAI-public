"""Public scalar arithmetic and inventions only. No external inputs."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from itertools import combinations, product
from math import comb
import sys


@cache
def tail(n, at, p):
    x,y = p.numerator,p.denominator
    return F(sum(comb(n,i)*x**i*(y-x)**(n-i) for i in range(at,n+1)), y**n)


def complement(n, at, p):
    # Independent lower-tail recursion using integer masses.
    x,y = p.numerator,p.denominator
    z = y-x
    mass = z**n
    below = 0
    for i in range(at):
        below += mass
        mass,rem = divmod(mass*(n-i)*x, (i+1)*z)
        assert not rem
    return 1-F(below,y**n)


def bound(m,n,a,b):
    assert 0<m<=n and 0<=a<=m and 0<=b<=n
    p = F(m,m+n)
    raw,den = tail(a+b,a,p),tail(m+n,m,p)
    assert raw==complement(a+b,a,p) and den==complement(m+n,m,p)
    return raw,den,min(1,raw/den)


def partitions(n,lim):
    if not n:
        yield ()
    for a in range(1,min(n,lim)+1):
        for rest in partitions(n-a,a):
            yield (a,)+rest


def tiny(freq,external,m):
    n = sum(freq)
    p = F(m,n)
    groups = []
    start = 0
    for f in freq:
        groups.append(((1<<f)-1)<<start)
        start += f
    scores, fixed, iid = {}, Counter(), Counter()
    conf = defaultdict(Counter)
    for mask in range(1<<n):
        k = mask.bit_count()
        a = tuple(j for j,g in enumerate(groups) if not external[j] and g&mask==g)
        b = tuple(j for j,g in enumerate(groups) if not external[j] and not g&mask)
        r = scores[mask] = tail(len(a+b),len(a),p)
        if k==m:
            fixed[r] += 1
        weight = m**k*(n-m)**(n-k)
        iid[r] += weight
        conf[tuple(sorted(a+b))][a] += weight
    assert sum(iid.values())==n**n and sum(fixed.values())==comb(n,m)
    for mask,r in scores.items():
        assert all(scores[mask|1<<i]<=r for i in range(n))
    for types, choices in conf.items():
        assert len(choices)==2**len(types)
        total = sum(choices.values())
        for a,weight in choices.items():
            mass = F(1)
            for j in types:
                u,v = m**freq[j],(n-m)**freq[j]
                assert F(u,u+v)<=p
                mass *= F(u if j in a else v,u+v)
            assert mass==F(weight,total)
    den = tail(n,m,p)
    x = y = 0
    for r in sorted(iid):
        x += fixed[r]
        y += iid[r]
        assert F(x,comb(n,m))*den <= F(y,n**n) <= r


def verify():
    count = 0
    for n in range(2,8):
        for freq in partitions(n,n):
            for external in product((False,True),repeat=len(freq)):
                for m in range(1,n//2+1):
                    tiny(freq,external,m)
                    count += 1
    print("Exact bag/external/capacity combinations",count)


def stress():
    # Same pooled occurrences; line clustering differs. A gets one of four.
    singles = list(range(16))
    base = [16,17]*8
    layouts = [[singles,base,base,base],
               [singles[4*i:4*i+4]+base[:12] for i in range(4)]]
    assert Counter(sum(layouts[0],[]))==Counter(sum(layouts[1],[]))
    for lines in layouts:
        for outside in (set(),{16,17}):
            results = Counter()
            for i,line in enumerate(lines):
                a,b = set(line),set(sum(lines[:i]+lines[i+1:],[]))
                x,y = len(a-b-outside),len(b-a-outside)
                results[x,y,bound(16,48,x,y)[2]] += 1
            print("Outside",len(outside),[(a,b,float(r),k) for (a,b,r),k in results.items()])
            assert sum(k for (_,_,r),k in results.items() if r<=F(1,200))==(1 if lines==layouts[0] else 0)
    # Fix even the observed sheet bags (first line vs rest). Outside has both fillers.
    def pack(counts):
        result, offset = [], 0
        for k in counts:
            result.append(singles[offset:offset+k]+base[:16-k])
            offset += k
        assert offset==16
        return result
    u,v = pack([8,8,0,0]),pack([8,4,2,2])
    assert u[0]==v[0] and Counter(sum(u[1:],[]))==Counter(sum(v[1:],[]))
    def upper(lines):
        return F(sum(len(set(line)-{16,17})>=8 for line in lines),4)
    assert (upper(u),upper(v))==(F(1,2),F(1,4))
    print("Fixed sheet bags, different whole-line tails",upper(u),upper(v))


def tables():
    # Published E2393 Hand 3 and E2394 full-block omissions (not matched draws).
    full = (226,2024,883)
    kept = {1:(195,1744,809),3:(182,1636,713),4:(187,1709,757),
            5:(172,1557,752),6:(168,1450,719)}
    rows = {s:tuple(x-y for x,y in zip(full,k)) for s,k in kept.items()}
    assert rows=={1:(31,280,74),3:(44,388,170),4:(39,315,126),
                  5:(54,467,131),6:(58,574,164)}
    assert tuple(map(sum,zip(*rows.values())))==(226,2024,665)
    print(rows)
    for i,j in combinations(sorted(rows,key=lambda s:rows[s][1]),2):
        _,m,a = rows[i]
        _,n,b = rows[j]
        raw,den,r = bound(m,n,a,b)
        gap = 100*(F(a,m)-F(b,n))
        print(i,j,*(format(float(x),".8g") for x in (gap,raw,den,r,min(1,10*r))))


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit(1)
    {"tiny":verify,"lines":stress,"tables":tables}[sys.argv[1]]()
