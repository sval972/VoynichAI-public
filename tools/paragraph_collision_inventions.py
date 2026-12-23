"""Binary inventions only. No readers, files, keyed offers or native outcomes."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product, combinations
from math import prod

P = (F(4,25), F(17,25))


def prob(bit, source):
    return P[source] if bit else 1-P[source]


def bits(n):
    return product((0,1), repeat=n)


def color(vertices, edges):
    """Number of proper two-colorings, including isolated vertices and loops."""
    adj = {v:set() for v in vertices}
    for a,b in edges:
        adj[a].add(b)
        adj[b].add(a)
    labels = {}
    count = 1
    for root in adj:
        if root in labels:
            continue
        count *= 2
        labels[root] = 0
        todo = [root]
        while todo:
            u = todo.pop()
            for v in adj[u]:
                if v not in labels:
                    labels[v] = 1-labels[u]
                    todo.append(v)
                elif labels[v] == labels[u]:
                    return 0
    return count


def compatible(layout, y):
    """One page, complete recorded (paragraph, phase-slot class) per bit."""
    assert len(layout)==len(y) and set(y)<={0,1}
    edges = [(p,q) for (i,(p,k)),(j,(q,l)) in combinations(enumerate(layout),2)
             if k==l and y[i]!=y[j]]
    return color({p for p,k in layout},edges)>0


def likelihood(layout, y, copied):
    """Tiny exact reference, sum latent labels, charge each actually drawn bit once."""
    ps = sorted({p for p,k in layout})
    assert len(ps)<=10 and len(layout)==len(y) and set(y)<={0,1}
    total = F(0)
    for labels in bits(len(ps)):
        s = dict(zip(ps,labels))
        cells = {}
        mass = F(1)
        for (p,k),v in zip(layout,y):
            key = s[p], k
            if copied and key in cells:
                if cells[key]!=v:
                    mass = F(0)
                    break
            else:
                cells[key] = v
                mass *= prob(v,s[p])
        total += mass
    return total/2**len(ps)


def independent_law(layout, copied):
    """Enumerate even unused source table bits. A separate check on marginalization."""
    ps = sorted({p for p,k in layout})
    table = sorted({(i,k) for _,k in layout for i in (0,1)})
    assert len(ps)+max(len(layout),len(table))<=12
    result = Counter()
    for labels in bits(len(ps)):
        s = dict(zip(ps,labels))
        rates = [P[i] for i,k in table] if copied else [P[s[p]] for p,k in layout]
        for b in bits(len(rates)):
            d = dict(zip(table,b))
            obs = tuple(d[s[p],k] for p,k in layout) if copied else b
            mass = prod(r if v else 1-r for v,r in zip(b,rates))
            result[obs] += F(mass,2**len(ps))
    assert sum(result.values())==1
    return result


def h(m,r):
    return r**m+(1-r)**m


def opportunities(layout):
    """One anonymous page, no outcomes. Exact probabilities under the ideal generators."""
    cells = defaultdict(Counter)
    para = defaultdict(Counter)
    for p,k in layout:
        cells[k][p] += 1
        para[p][k] += 1
    edges = set()
    within = across = packing = 0
    draws = F(0)
    for row in cells.values():
        draws += 2*(1-F(1,2**len(row)))
        for p,n in row.items():
            if n>1:
                edges.add((p,p))
            within += n*(n-1)//2
            packing += n//2
        for p,q in combinations(row,2):
            edges.add((p,q))
            across += row[p]*row[q]
    # For a visible repeat in one paragraph the hard contradiction under fresh
    # draws is at least one mixed cell. The label is shared across its cells.
    no_conflict = prod((sum(prod(h(n,r) for n in counts.values()) for r in P)/2
                        for counts in para.values()), start=F(1))
    no_collision = F(color(para,edges),2**len(para))
    # Disjoint within-cell pairs. P(zero), P(exactly one) mismatching pair.
    zero,one = F(1),F(0)
    for row in para.values():
        t = sum(n//2 for n in row.values())
        p0 = sum(h(2,r)**t for r in P)/2
        p1 = sum(t*(1-h(2,r))*h(2,r)**(t-1) for r in P)/2 if t else F(0)
        zero,one = zero*p0, one*p0+zero*p1
    # Optional sensitivity under independently flipped copies (invented 1% example).
    safe_flip = prod(h(n,F(1,100)) for row in para.values() for n in row.values())
    return dict(sites=len(layout), repeated_sites=sum(sum(r.values()) for r in cells.values()
                 if sum(r.values())>1), visible=len(cells), expected_draws=draws,
                within=within, across=across, expected_pairs=within+F(across,2),
                disjoint_within=packing, collision=1-no_collision,
                within_rejection=1-no_conflict, zero=zero, one=one, two_disjoint=1-zero-one,
                copy_false_within=1-safe_flip)


def census(witnesses):
    """Artificial nonidentifying data. Never combine readings.
    Each witness maps synthetic sheet -> page -> triples of (occurrence, paragraph, cell).
    Local occurrence equality only checks donor/target reuse, then gets discarded.
    """
    result = {}
    for view,sheets in witnesses.items():
        pages = set()
        numeric = Counter()
        safe = [F(1)]*3
        zero,one = F(1),F(0)
        sheet_effect = F(0)
        for sheet, sides in sheets.items():
            active = False
            ta = tb = nt = 0
            repeats = False
            for page,triples in sides.items():
                if page in pages or page is None:
                    raise ValueError("page")
                pages.add(page)
                layout = []
                seen = set()
                for triple in triples:
                    if len(triple)!=3:
                        raise ValueError("partial")
                    a,b,c = triple
                    if a[1]!=b[1] or a[1]==c[1]:
                        raise ValueError("roles")
                    nt += 1
                    ta += a[2]==b[2]
                    tb += a[2]==c[2]
                    for occurrence,p,k in triple:
                        if None in (occurrence,p,k) or occurrence in seen:
                            raise ValueError("address")
                        seen.add(occurrence)
                        layout.append((p,k))
                r = opportunities(layout)
                for key in ("sites","repeated_sites","visible","expected_draws","within","across",
                            "expected_pairs","disjoint_within"):
                    numeric[key] += r[key]
                numeric["triples"] += len(triples)
                numeric["pages"] += bool(triples)
                numeric["within_pages"] += bool(r["within"])
                numeric["recurrent_pages"] += bool(r["within"]+r["across"])
                for j,k in enumerate(("collision","within_rejection","copy_false_within")):
                    safe[j] *= 1-r[k]
                zero,one = zero*r["zero"],one*r["zero"]+zero*r["one"]
                repeats |= bool(r["within"])
                active |= bool(triples)
            numeric["sheets"] += active
            numeric["within_sheets"] += repeats
            if nt:
                sheet_effect += F(44*ta-22*tb,125*nt)
        assert numeric["sites"]==3*numeric["triples"]
        result[view] = dict(numeric, collision=1-safe[0],within_rejection=1-safe[1])
        result[view].update(two_disjoint=1-zero-one,copy_false_within=1-safe[2],
                difference_shift=sheet_effect/numeric["sheets"] if numeric["sheets"] else None)
    return result


def brute(layout):
    """Separate enumerations of source occupancy, disjoint matching and rejection."""
    r = opportunities(layout)
    ps = sorted({p for p,k in layout})
    v = Counter()
    for z in bits(len(ps)):
        c = Counter((z[ps.index(p)],k) for p,k in layout)
        v["collision"] += int(len(c)<len(layout))
        v["expected_draws"] += len(c)
        v["expected_pairs"] += sum(x*(x-1)//2 for x in c.values())
    for k in ("collision","expected_draws","expected_pairs"):
        assert r[k]==F(v[k],2**len(ps))
    pairs = [(i,j) for i,j in combinations(range(len(layout)),2) if layout[i]==layout[j]]
    assert len(pairs)==r["within"]
    assert len(pairs)+r["across"]==sum(k==l for (_,k),(_,l) in combinations(layout,2))
    assert r["disjoint_within"]==max(n for n in range(len(layout)//2+1)
        for selected in combinations(pairs,n) if len({i for pair in selected for i in pair})==2*n)
    laws = [independent_law(layout,b) for b in (False,True)]
    fresh,copy = laws
    packed = []
    for edge in pairs:
        if all(set(edge).isdisjoint(other) for other in packed):
            packed.append(edge)
    for y in bits(len(layout)):
        assert compatible(layout,y)==bool(copy[y])
        assert all(law[y]==likelihood(layout,y,flag) for flag,law in enumerate(laws))
    assert sum(m for y,m in fresh.items() if any(y[i]!=y[j] for i,j in pairs))==r["within_rejection"]
    assert sum(m for y,m in fresh.items() if sum(y[i]!=y[j] for i,j in packed)>=2)==r["two_disjoint"]
    tv = sum(abs(m-copy[y]) for y,m in fresh.items())/2
    excluded = sum(m for y,m in fresh.items() if y not in copy)
    assert r["within_rejection"]<=excluded<=tv<=min(r["collision"],F(44,125)*r["expected_pairs"])
    return tv,excluded


def compress(y):
    a = list(zip(*[y[i:i+3] for i in range(0,len(y),3)]))
    return tuple(sum(u==v for u,v in zip(a[0],b)) for b in a[1:])+(sum(a[0]),)


def examples():
    # 2 observations per paragraph on the edges of a triangle. One wrong bit repairs it.
    triangle = [(0,0),(1,0),(1,1),(2,1),(2,2),(0,2)]
    y = (0,1)*3
    assert not compatible(triangle,y)
    assert all(compatible(triangle,y[:i]+(1-y[i],)+y[i+1:]) for i in range(6))
    print("triangle TV, rejection", brute(triangle))
    assert opportunities(triangle)["collision"]==1
    assert compatible(triangle,(0,)*6)
    assert compatible(triangle[:-1],y[:-1])
    assert compatible([(0,0),(1,0),(2,0)],(0,1,0))
    # A real same-paragraph repeated cell and one cross-paragraph repeat.
    assert brute([(0,1),(0,1)])==(F(44,125),)*2
    assert brute([(0,0),(1,0)])==(F(22,125),0)
    assert brute([(0,0),(1,1)])==(0,0)
    assert opportunities([(0,0),(0,1),(1,0),(1,1)])["collision"]==F(1,2)
    assert likelihood([(0,0),(0,1)],(1,1),False)!=F(42,100)**2
    assert likelihood([(0,0),(1,1)],(1,1),False)==F(42,100)**2
    assert likelihood([(0,0),(1,0)],(0,1),True)==F(389,5000)*2
    # Both triples t,a,b. Only t1 and a2 have the same phase and ordinal.
    sites = [(0,1,0),(0,2,0),(1,3,1),(0,3,0),(0,5,0),(1,2,1)]
    layout = [(p,(i%4,j)) for p,i,j in sites]
    assert opportunities(layout)["within"]==1
    assert opportunities([(p,(i%5,j)) for p,i,j in sites])["within"]==0
    u,v = (0,0,0,0,1,1),(0,1,1,0,0,0)
    assert compress(u)==compress(v)==(1,1,0)
    assert not compatible(layout,u) and compatible(layout,v)
    assert compatible(layout,(0,0,0,0,0,0))
    assert compatible(layout,u[:4]+(0,)+u[5:])
    # Six unique visible positions give an exact tie for every observation.
    assert all(likelihood([(p,i) for i,(p,k) in enumerate(layout)],w,True)==likelihood(layout,w,False)
               for w in bits(6))
    brute_laws = [independent_law(layout,b) for b in (False,True)]
    for kind in ("full","compressed","difference"):
        def key(w):
            ta,tb,t = compress(w)
            return {"full":w,"compressed":(ta,tb,t),"difference":ta-tb}[kind]
        fresh,copy = [Counter(),Counter()]
        for w in bits(6):
            for arm,law in enumerate((fresh,copy)):
                law[key(w)]+=likelihood(layout,w,arm)
        tv=sum(abs(prob-copy[w]) for w,prob in fresh.items())/2
        # Independent check via the maximizing event, generated from whole tables.
        event = {x for x in fresh if fresh[x]>copy[x]}
        m,n = [sum(v for w,v in law.items() if key(w) in event) for law in brute_laws]
        assert m-n == tv
        print(kind,tv,float(tv))
        if kind=="full":
            assert tv==F(44,125)
        else:
            assert tv<F(44,125)
    print("likelihoods",[(likelihood(layout,w,False),likelihood(layout,w,True)) for w in (u,v)])
    for l in ([(0,0)]*4,[(0,0)]*3+[(1,0)]*2,[(0,0),(0,1),(0,0),(1,2)]):
        brute(l)
    # Separate pages sharing every local label must still be independent.
    triple = [(1,0,1),(2,0,2),(3,1,3)]
    seen = [(1,0,1),(2,0,1),(3,1,2)]
    result = census({"a":{1:{1:[triple],2:[triple]}}, "b":{1:{1:[seen]}}})
    assert result["a"]["sites"]==6 and not result["a"]["collision"]
    assert result["b"]["sites"]==3 and result["b"]["within_rejection"]==F(44,125)
    assert result["b"]["copy_false_within"]==F(198,10000)
    assert result["b"]["difference_shift"]==F(44,125)
    assert census({"empty":{}})["empty"]["difference_shift"] is None
    cross = [(1,0,1),(2,0,2),(3,1,1)]
    panel = census({"c":{1:{1:[seen],2:[seen]},2:{3:[cross]}}})["c"]
    assert panel["difference_shift"]==F(11,125) and panel["within_sheets"]==1
    assert panel["two_disjoint"]==F(44,125)**2
    assert opportunities([(0,1)]*4)["two_disjoint"] == sum((2*r*(1-r))**2 for r in P)/2
    assert opportunities([(0,1)]*2+[(1,1)]*2)["two_disjoint"] == F(44,125)**2
    for wrong in ([triple,triple],[triple[:2]], [[(0,0,1),(1,0,2),(2,0,None)]]):
        try:
            census({"test":{1:{0:wrong}}})
        except ValueError:
            continue
        raise AssertionError("invalid layout accepted")


if __name__=="__main__":
    for n in range(5):
        for small in product(product(range(2),repeat=2),repeat=n):
            brute(small)
    examples()
    print("341 small layouts and adversarial checks passed")
