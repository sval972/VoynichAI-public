"""Two conditional spelling tests on invented multigraphs. No inputs."""
from collections import Counter
from fractions import Fraction as F
from functools import cache
from itertools import combinations,product
from math import comb,prod

RATES = (1,2,4)


@cache
def multiply(a,b):
    out = [0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):
            out[i+j] += x*y
    return tuple(out)


def poly(terms):
    a = (1,)
    for row in terms:
        a = multiply(a,row)
    return a


def vertices(kind,n):
    # Vertex = mask of incident edges, own marks. All examples have n/2 total marks.
    assert n%2==0
    center = (((1<<n)-1,n//2),)
    leaves = tuple((1<<i,int(i<n//2)) for i in range(n))
    if kind=='parallel':
        return center,center
    if kind=='Lstar':
        return center,leaves
    if kind=='Rstar':
        return leaves,center
    assert kind=='cycle'
    def side(start):
        return tuple(((1<<i)|(1<<((i+1)%n)),1) for i in range(start,n,2))
    return side(0),side(1)


def banks(verts):
    factors = [tuple(sum(c) for c in combinations([1<<i for i in range(v.bit_length()) if v>>i&1],m))
               for v,m in verts]
    return [sum(t) for t in product(*factors)]


def conditional(verts,other):
    def factor(v,m):
        h,n = (v&other).bit_count(),v.bit_count()
        return tuple(comb(h,k)*comb(n-h,m-k) for k in range(m+1))
    return poly(factor(v,m) for v,m in verts)


def tail(row,t):
    assert row[t]>0
    return 20*sum(row[t:])<=sum(row)


@cache
def component(kind,n):
    # Aggregate assignments by T and BOTH conditional null polynomials.
    assert n<=12
    left,right = vertices(kind,n)
    y,q = banks(left),banks(right)
    def verify(vertices,choices,fixed):
        table = {}
        for x in fixed:
            row = conditional(vertices,x)
            freq = Counter((x&z).bit_count() for z in choices)
            assert sum(row)==len(choices)
            for r in RATES:
                a = [v*r**k for k,v in enumerate(row)]
                b = Counter()
                for k,w in freq.items():
                    b[k] = w*r**k
                assert sum(a)==sum(b.values())
                assert all(b[k]==m for k,m in enumerate(a))
            table[x] = row
        return table
    pL,pR = verify(left,y,q),verify(right,q,y)
    return Counter(((a&b).bit_count(),pL[b],pR[a]) for a in y for b in q)


def merge(components):
    tab = {(0,(1,),(1,)):1}
    for sub in components:
        out = Counter()
        for (s,a,b),n in tab.items():
            for (t,c,d),m in sub.items():
                out[s+t,multiply(a,c),multiply(b,d)] += n*m
        tab = out
    return tab


def powers(table,r):
    den = 0
    both = l = h = 0
    for (t,a,b),n in table.items():
        w = n*r**t
        den += w
        i,j = tail(a,t),tail(b,t)
        l += i*w
        h += j*w
        both += i*j*w
    return tuple(F(v,den) for v in (l,h,both))


def central(n):
    # A single bank of n parallel labeled edges. Choose y, then q by intersection.
    m = n//2
    row = tuple(comb(m,k)**2 for k in range(m+1))
    assert sum(row)==comb(n,m)
    return {(k,row,row):w*sum(row) for k,w in enumerate(row)}


def independent(spec):
    # Generate complete vectors subject to the given totals, then count null
    # tails by direct row and column ranking of their overlap matrix.
    verts = [[],[]]
    n = 0
    for kind,size in spec:
        for bank,part in zip(verts,vertices(kind,size)):
            bank.extend((mask<<n,m) for mask,m in part)
        n += size
    assert n<=12
    y,q = [[x for x in range(1<<n) if all((x&mask).bit_count()==m for mask,m in v)]
           for v in verts]
    matrix = [[(i&j).bit_count() for j in q] for i in y]
    def wins(seq):
        return {v for v in set(seq) if 20*sum(t>=v for t in seq)<=len(seq)}
    cols = list(map(wins,zip(*matrix)))
    rows = list(map(wins,matrix))
    counts = Counter((t,t in cols[j],t in rows[i]) for i,line in enumerate(matrix)
                     for j,t in enumerate(line))
    for r in RATES:
        outcome = [0,0,0]
        den = 0
        for (t,a,b),n in counts.items():
            x = n*r**t
            den += x
            for i,v in enumerate([a,b,a and b]):
                outcome[i] += x*v
        yield tuple(F(w,den) for w in outcome)


CASES = {
    "L centers":(("Lstar",6),)*2,
    "opposing":(("Lstar",6),("Rstar",6)),
    "12-cycle":(("cycle",12),),
    "4-cycles":(("cycle",4),)*3,
    "6+6 mixed":(("cycle",6),("parallel",6)),
    "6+6 parallel":(("parallel",6),)*2
}


def check():
    for k in (2,4,6,8):
        assert component('parallel',k)==central(k)
    for spec in list(CASES.values())+[(('parallel',12),)]:
        tab = central(12) if spec==(('parallel',12),) else merge(component(*s) for s in spec)
        assert list(independent(spec))==[powers(tab,r) for r in RATES]
    assert powers(component('Lstar',6),1)==(F(1,20),0,0)
    assert powers(merge([component('Lstar',6),component('Rstar',6)]),1)[2]==F(1,400)
    for name,spec in CASES.items():
        sub = merge(component(*s) for s in spec)
        mirror = { (t,b,a):n for (t,a,b),n in sub.items() }
        for r in RATES:
            i,j,k = powers(sub,r)
            assert powers(mirror,r)==(j,i,k)
    for n in (12,48,96):
        for name in ['single parallel',*CASES]:
            if name=='single parallel':
                table = central(n)
            else:
                block = merge(component(*s) for s in CASES[name])
                table = merge([block]*(n//12))
                assert sum(table.values())==sum(block.values())**(n//12)
            rates = [powers(table,r) for r in RATES]
            assert max(rates[0])<=F(1,20)
            assert all(k<=min(i,j) for i,j,k in rates)
            print(n,name,*['/'.join('%.7g'%x for x in triple) for triple in rates],flush=True)
        multiply.cache_clear()


if __name__=="__main__":
    assert __debug__
    check()
