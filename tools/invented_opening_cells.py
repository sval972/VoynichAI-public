"""Within-line opening permutations. Only invented strings and published sizes."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from math import prod
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from invented_opening_power import SIZES, BITS, word


def flags(w):
    return (int(w.startswith("q")), int(w.removeprefix("q").startswith("o")),
            int(w.endswith("y")))


def kernels(role, y):
    # Whole-word reference has two exceptions and unequal ending rates.
    raw = {"q": 1, "qq": 2}
    base = {}
    for o, e in product(BITS, repeat=2):
        u = word(0,o,e)
        base[u] = 1 + 3*(o == e) + role*o
        raw[u] = 1 + 2*(o == e) + role
        raw["q"+u] = 1 + 3*o + 2*(e == o) + role*e
    total = sum(raw.values())
    byq = [sum(v for w,v in raw.items() if flags(w)[0] == q) for q in BITS]
    add, whole = {}, {}
    for w, v in raw.items():
        q,o,e = flags(w)
        u = w.removeprefix("q")
        a = 2+4*y+role
        whole[w] = F(v*(a if q else 10-a), 10*byq[q])
        t = 1+3*y+2*o+role
        add[w] = F(v, 2*total) + F(base.get(u,0)*(t if q else 10-t), 20*sum(base.values()))
        if w in ("q","qq"):
            assert add[w] == F(v, 2*total)
    for law in (add,whole):
        assert sum(law.values()) == 1 and min(law.values()) > 0
        yes = [sum(v for w,v in law.items() if flags(w)[1:] == (o,1)) for o in BITS]
        mass = [sum(v for w,v in law.items() if flags(w)[1] == o) for o in BITS]
        assert yes[0]*mass[1] != yes[1]*mass[0]
    return add,whole


def enumerate_lines():
    roles = (0,1,1,2)  # second, two interior, last
    laws = {(r,y): kernels(r,y) for r,y in product(range(3), BITS)}
    alphabet = tuple(laws[0,0][0])
    # Same sequences, crossed checks of both nulls on each actual generator.
    cells = {(g,fix): defaultdict(Counter) for g,fix in product(BITS,repeat=2)}
    mass = Counter()
    for first in BITS:
        for seq in product(alphabet, repeat=4):
            qs,os,es = zip(*map(flags,seq))
            ys = (first,)+es[:-1]
            for g in BITS:
                p = prod(laws[r,y][g][w] for w,r,y in zip(seq,roles,ys))
                mass[g,first] += p
                for fix in BITS:
                    totals = Counter((r,e,q if fix else None)
                                     for r,e,q,o in zip(roles,es,qs,os) if o)
                    key = (first, es, qs if fix else None, tuple(sorted(totals.items())))
                    cells[g,fix][key][os] += p
    assert set(mass.values()) == {1}
    for (g,fix), groups in cells.items():
        mobile = unequal = 0
        for (first,es,qs,_), table in groups.items():
            # Check every possible swap, including all fixed cases.
            for os,p in table.items():
                can = es[1] == es[2] and (not fix or qs[1] == qs[2]) and os[1] != os[2]
                assert len(table) == 1+can
                if can:
                    swapped = os[0],os[2],os[1],os[3]
                    assert table[swapped] > 0
                    if g == fix:
                        assert table[swapped] == p
            if len(table) == 2 and es[0] != es[1]:
                mobile += 1
                unequal += len(set(table.values())) != 1
        assert mobile and (unequal == 0) == (g == fix)
        print("generator", "AW"[g], "condition Q", fix, "mobile cells", mobile, "unequal", unequal)


def failures():
    # Slot index alone predicts O with two interior slots. No response to Y.
    # E(second), E(interior 1), E(interior 2) fixed to 1,0,0. Q constant.
    def aligned(p, q, keep):
        a = p*(1-q)
        b = (1-p)*q*keep
        return a/(a+b)
    assert aligned(F(9,10),F(1,10),1) == F(81,82)
    assert aligned(F(1,2),F(1,2),0) == 1
    # Opposite strata give the null mean despite strong nonexchangeability.
    assert aligned(F(9,10),F(1,10),1)+aligned(F(1,10),F(9,10),1) == 1


def hidden_differences():
    """Two different mechanisms, both uniform in both proposed tests."""
    def prob(x, p):
        return p if x else 1-p
    def rate(flag):
        return F(1+3*flag, 5)
    for g in "WA":
        summaries = []
        for y in BITS:
            law = {}
            for e,q,o in product(BITS,repeat=3):
                if g == "W":
                    pair = prob(q,F(1+2*y,4))*prob(e,rate(q))
                else:
                    pair = prob(q,(rate(e)+rate(y))/2)/2
                law[e,q,o] = pair*prob(o,rate(e))
            assert sum(law.values()) == 1
            for e in BITS:
                for marks in ((0,), (1,), BITS):
                    s = sum(law[e,q,o] for q,o in product(marks,BITS))
                    assert sum(law[e,q,1] for q in marks) == rate(e)*s
            summaries.append((sum(v for (e,q,o),v in law.items() if e),
                              sum(v for (e,q,o),v in law.items() if o),
                              sum(law[1,1,o] for o in BITS) /
                              sum(law[e,1,o] for e,o in product(BITS,repeat=2))))
        if g == "W":
            assert summaries[1][0]-summaries[0][0] == F(3,10)
            assert summaries[1][1]-summaries[0][1] == F(9,50)
        else:
            assert [s[2] for s in summaries] == [F(5,7),F(8,13)]


def profile(m):
    """Max number of discordant pairs and max disjoint, separately."""
    both = set()
    for z in product(BITS, repeat=m+1):
        # Starts at second word's ending. Interior i is the edge Y_i -> E_i.
        c = Counter(zip(z,z[1:]))
        total = sum(c[0,e]*c[1,e] for e in BITS)
        disjoint = sum(min(c[0,e],c[1,e]) for e in BITS)
        if m <= 5:
            # Independent positional check. O=Y, constant Q attains every edge.
            edges = [(i,j) for j in range(m) for i in range(j)
                     if z[i] != z[j] and z[i+1] == z[j+1]]
            assert len(edges) == total
            assert max(sum(bits) for bits in product(BITS,repeat=len(edges))
                       if len({i for edge,b in zip(edges,bits) if b for i in edge})
                       == 2*sum(bits)) == disjoint
        both.add((total,disjoint))
    return max(x for x,y in both), max(y for x,y in both)


def ceiling(lines, available, vals):
    # Remaining lines may have zero interiors. Max-plus DP on interior counts.
    best = {0:0}
    for j in range(lines):
        nxt = {}
        for used, score in best.items():
            low = max(0, available-used-(lines-1-j)*(len(vals)-1))
            for i in range(low,min(len(vals), available-used+1)):
                nxt[used+i] = max(nxt.get(used+i,-1),score+vals[i])
        best = nxt
    return best[available]


def bounds():
    scores = [profile(m) for m in range(12)]
    print("per line all/disjoint by interior count", scores)
    for name, (l,w,x,z,cap) in SIZES.items():
        values = list(zip(*scores[:cap-2]))
        def one(n, k):
            count = k-3*n
            return (count, *(ceiling(n,count,v) for v in values))
        train, extra = one(l,w), one(x,z)
        print(name, train, "pooled",tuple(a+b for a,b in zip(train,extra)))
    for targets,lines in ((5000,682),(12676,1575)):
        interior = targets-2*lines
        print("historical frame", interior, interior//2)


if __name__ == "__main__":
    enumerate_lines()
    failures()
    hidden_differences()
    bounds()
