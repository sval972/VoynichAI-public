"""Invented class observations only. Integer grid upper bounds and exact fixed designs."""
from fractions import Fraction as F
from itertools import product
from math import comb

DEN = 200
LAWS = {"A": (28, 28), "W": (15, 41)}
D = 2048
UNIT = 2**52
BITS = (0, 1)


def branch(p, bit):
    return p if bit else DEN-p


def table(P, N):
    # Store (unnormalized branch mass, grid cell, interpolation numerator).
    def edge(i, a, b):
        u, v = i*a, (D-i)*b
        k, r = divmod(D*u, u+v)
        assert 0 <= k <= D and (k < D or not r)
        return u+v, k, r
    return [[tuple(edge(i, branch(p,bit), branch(n,bit)) for bit in BITS)
             for p,n in zip(P,N)] for i in range(D+1)]


def advance(prev, edges):
    out = []
    for choices in edges:
        best = 0
        for pair in choices:
            val = 0
            for mass,k,r in pair:
                val += (mass-r)*prev[k]
                if r:
                    val += r*prev[k+1]
            best = max(best,val)
        out.append((best+D*DEN-1)//(D*DEN))
    assert out[0] == 0 and out[-1] == UNIT
    return out


def trees(depth, P, N):
    # List all deterministic action trees (actions indexed like a binary heap).
    # For each tree and class history directly multiply both path probabilities.
    totals = []
    for tree in product(BITS, repeat=2**depth-1):
        leaves = []
        for path in product(BITS, repeat=depth):
            idx, a, b = 0, 1, 1
            for j in path:
                y = tree[idx]
                a *= branch(P[y],j)
                b *= branch(N[y],j)
                idx = 2*idx+1+j
            leaves.append((a,b))
        assert sum(a for a,b in leaves) == sum(b for a,b in leaves) == DEN**depth
        totals.append(leaves)
    return totals


def check_short(depth, P, N, grid):
    policies = trees(depth,P,N)
    for i in (0, D//2, 1347, 1460, 1535, 1536, 1579, 1632, 1900, D):
        direct = max(sum(max(0,i*a-3*(D-i)*b) for a,b in leaves) for leaves in policies)
        if depth <= 2:
            brute = max(sum(bit*(i*a-3*(D-i)*b) for bit,(a,b) in zip(dec,leaves))
                        for leaves in policies for dec in product(BITS,repeat=len(leaves)))
            assert brute == direct
        slack = F(grid[i],UNIT) - F(direct,D*DEN**depth)
        assert 0 <= slack <= F(depth,D)+F(depth,UNIT)
    # Also check linear interpolation away from grid nodes.
    for x in (F(2,3),F(35,47),F(7,9)):
        k = int(D*x)
        frac = D*x-k
        upper = ((1-frac)*grid[k]+frac*grid[k+1])/UNIT
        direct = max(sum(max(0,x*a-3*(1-x)*b) for a,b in leaves) for leaves in policies)
        assert upper >= direct/DEN**depth


def binom_weights(n,p):
    return [comb(n,i)*p**i*(DEN-p)**(n-i) for i in range(n+1)]


def balanced(n, P, N):
    # Y=0 for floor(n/2), Y=1 for the rest. Order is immaterial here.
    n0 = n//2
    ns = (n0,n-n0)
    def blocks(law):
        return [binom_weights(k,p) for k,p in zip(ns,law)]
    (p0,p1),(b0,b1) = blocks(P),blocks(N)
    # Sort by an integer multiple of LR. Verify the ordering by cross products.
    ranks = [[(p*(DEN-b))**i * (b*(DEN-p))**(k-i) for i in range(k+1)]
             for k,p,b in zip(ns,P,N)]
    rows = sorted(((i,j) for i in range(ns[0]+1) for j in range(ns[1]+1)),
                  key=lambda ij:ranks[0][ij[0]]*ranks[1][ij[1]], reverse=True)
    den = DEN**n
    x,y,gain = 0,0,0
    prev = cut = None
    for i,j in rows:
        a,b = p0[i]*p1[j],b0[i]*b1[j]
        if prev is not None:
            assert prev[0]*b > prev[1]*a
        prev = a,b
        gain += max(0,a-3*b)
        if cut is None and 20*(y+b)>den:
            gamma = F(den-20*y,20*b)
            assert 0 <= gamma < 1 and (y+gamma*b)/den == F(1,20)
            cut = (i,j,F(a,b),gamma,(x+gamma*a)/den)
        x,y = x+a,y+b
    assert x == y == den
    assert cut[-1] <= F(3,20)+F(gain,den)
    return F(gain,den),cut


def run(alt, null):
    print("alternative",alt,"null",null)
    P,N = LAWS[alt],LAWS[null]
    edges = table(P,N)
    assert UNIT % D == 0
    v = [max(0,4*i-3*D)*(UNIT//D) for i in range(D+1)]
    for n in range(125):
        if n:
            v = advance(v,edges)
        if n <= 3:
            check_short(n,P,N,v)
        if n in (101,124):
            bound = F(3,20)+F(2*v[D//2],UNIT)
            print(n, "upper", bound, float(bound), "below .8",bound < F(4,5))
            gain,cut = balanced(n,P,N)
            assert F(3,20)+gain <= bound
            show(n,cut)
    show(396,balanced(396,P,N)[1])


def show(n,cut):
    print(n,"fixed i j LR gamma power",*cut[:2],*(f"{float(z):.10f}" for z in cut[2:]))


if __name__=="__main__":
    assert __debug__
    run("W","A")
    run("A","W")
