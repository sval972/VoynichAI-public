"""Separate arithmetic on hard-coded inventions only. No files or experiment imports."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
from math import lcm, prod
import sys
import time

# Previously published upper/lower cutoffs, size and miss probabilities
# (rounded control values only). No historic distributions or assignments.
REFERENCE = {
    'ZL': (21,37,'0.03939799502535','0.04379511975451','0.000418735279578','0.000126034886925'),
    'ZL-uneven': (21,38,'0.0400483618658','0.04893350382349','0.000373623882195','0.00008534678123917'),
    'IT': (31,162,'0.047843705551','0.04998199299065','1.11954537838e-19','1.060614214173e-25'),
    'IT-uneven': (30,152,'0.04938303887308','0.04583881080546','1.8315634262e-19','1.074534133516e-23'),
}


def invented(name):
    small = name.startswith('ZL')
    counts = [22,72,16,148] if small else [253,20,26,532]
    six,four,g,k = counts
    lead = (15,1) if small else (40,0)
    first = int(name.endswith('uneven'))
    rows = [[] for _ in range(g)]
    if first:
        rows[0] = [(6,3,3)]*lead[0]+[(4,2,2)]*lead[1]
        six,four = six-lead[0],four-lead[1]
    for i in range(six+four):
        rows[first+i%(g-first)].append((6,3,3) if i<six else (4,2,2))
    return rows,k


def assignments(cell):
    n,y,m = cell
    return [len(set(t)&set(range(y))) for t in combinations(range(n),m)]


def extend(poly,row):
    out = Counter()
    for k,n in row.items():
        for i,m in poly.items():
            out[k+i] += n*m
    return out


def marginals(groups,K):
    # Unshifted coordinates, products on each side of the omitted group.
    rows = []
    for group in groups:
        p = Counter({0:1})
        for cell in group:
            p = extend(p,Counter(assignments(cell)))
        rows.append(p)
    prefix = [Counter({0:1})]
    for row in rows:
        prefix.append(extend(prefix[-1],row))
    total = prefix[-1][K]
    assert total
    suffix = Counter({0:1})
    tables = []
    for i in reversed(range(len(rows))):
        row = rows[i]
        counts = {x:f*sum(w*suffix[K-x-h] for h,w in prefix[i].items())
                  for x,f in row.items()}
        assert sum(counts.values())==total
        mu = sum(Q(x*c,total) for x,c in counts.items())
        var = sum((x-mu)**2*c/total for x,c in counts.items())
        points = {x:min(16,int((x-mu)**2/var)) if var else 0 for x,c in counts.items() if c}
        tables.append((row,points))
        suffix = extend(suffix,row)
    assert suffix==prefix[-1]
    return tables[::-1],total


def factor(row,wide):
    if not wide:
        return row
    # Mixture of two separately normalized laws, then clear denominators.
    p,q = sum(row.values()),sum(n*16**k for k,n in row.items())
    mass = {k:(Q(n,p)+Q(n*16**k,q))/2 for k,n in row.items()}
    assert sum(mass.values())==1
    scale = lcm(*(v.denominator for v in mass.values()))
    return {k:int(scale*v) for k,v in mass.items()}


def mass(tables,K,wide):
    # Indexed by statistic, then the unshifted total. Drop totals impossible
    # given remaining group endpoints. Keep all reachable integer scores.
    factors = [(factor(row,wide),points) for row,points in tables]
    remaining_lo = sum(min(p) for r,p in factors)
    remaining_hi = sum(max(p) for r,p in factors)
    # Restrict intermediate total ranges without reversing the overlap axis.
    left = right = 0
    prev = {0:[1]}
    verify = Counter({0:1})
    for row,points in factors:
        remaining_lo -= min(points)
        remaining_hi -= max(points)
        lo = max(left+min(points),K-remaining_hi)
        hi = min(right+max(points),K-remaining_lo)
        verify = extend(verify,row)
        nxt = {}
        for j,vector in prev.items():
            nz = [(i,n) for i,n in enumerate(vector,left) if n]
            if not nz:
                continue
            for k,s in points.items():
                if nz[0][0]+k>hi or nz[-1][0]+k<lo:
                    continue
                target = j+s
                if target not in nxt:
                    nxt[target] = [0]*(hi-lo+1)
                dest = nxt[target]
                mult = row[k]
                for i,n in nz:
                    if i+k<lo:
                        continue
                    if i+k>hi:
                        break
                    dest[i+k-lo] += n*mult
        left,right,prev = lo,hi,nxt
    assert left==right==K
    out = {s:v[0] for s,v in prev.items() if v[0]}
    assert sum(out.values())==verify[K]
    return out


def tails(counts,high):
    acc = 0
    den = sum(counts.values())
    answer = {}
    for s in sorted(counts,reverse=high):
        acc += counts[s]
        answer[s] = Q(acc,den)
    return answer


def direct(groups,K):
    # Cartesian product over labeled local assignments, with explicit rate menus.
    options = [[sum(a) for a in product(*(assignments(c) for c in g))] for g in groups]
    pooled = [v for v in product(*options) if sum(v)==K]
    avg = [Q(sum(x),len(x)) for x in zip(*pooled)]
    var = [sum((x-m)**2 for x in col)/len(col) for col,m in zip(zip(*pooled),avg)]
    scores = {v:sum(min(16,(x-m)**2//w) for x,m,w in zip(v,avg,var) if w) for v in pooled}
    varied = Counter()
    for menu in product((1,16),repeat=len(groups)):
        z = prod(sum(r**k for k in x) for r,x in zip(menu,options))
        for v,copies in Counter(pooled).items():
            varied[scores[v]] += Q(copies*prod(r**k for r,k in zip(menu,v)),z)
    return scores,Counter(scores[v] for v in pooled),varied


def check():
    a,b,c,d,e = (2,1,1),(4,2,2),(3,3,1),(3,2,2),(4,0,3)
    cases = [((c,),(e,)),((a,),(b,),(c,d)),((a,b),(b,),(a,)),
             ((a,),(a,),(a,),(a,)),((b,b),(d,),(b,),(e,)),((d,d),(b,b),(c,a)),
             ((b,b),(b,b),(b,b)),((a,a,a),(a,a),(a,),(a,a))]
    tested = vectors = 0
    for groups in cases:
        for K in range(sum(max(0,y+m-n) for g in groups for n,y,m in g),
                       1+sum(min(y,m) for g in groups for n,y,m in g)):
            tables,total = marginals(groups,K)
            values,raw,mixed = direct(groups,K)
            assert sum(raw.values())==total
            for v,t in values.items():
                assert sum(p[x] for (w,p),x in zip(tables,v))==t
            for wide,counts in [(False,raw),(True,mixed)]:
                law = mass(tables,K,wide)
                assert law.keys()==counts.keys()
                for t,p in tails(law,not wide).items():
                    expected = sum(n for s,n in counts.items() if (s<=t if wide else s>=t))
                    assert p==Q(expected,sum(counts.values()))
                    assert Q(law[t],sum(law.values()))==Q(counts[t],sum(counts.values()))
            tested += 1
            vectors += len(values)
    assert tails({1:19,3:1},True)[3]==tails({1:1,2:19},False)[1]==Q(1,20)
    print('direct totals, score vectors',tested,vectors)


def control(name):
    start = time.process_time()
    rows,K = invented(name)
    tables,total = marginals(rows,K)
    common,wide = [mass(tables,K,flag) for flag in (False,True)]
    assert total==sum(common.values()) and common.keys()==wide.keys()
    upper,lower = tails(common,True),tails(wide,False)
    u = min(t for t,p in upper.items() if 20*p<=1)
    l = max(t for t,p in lower.items() if 20*p<=1)
    assert (u,l)==REFERENCE[name][:2]
    got = [upper[u],lower[l],
           Q(sum(v for s,v in wide.items() if s<u),sum(wide.values())),
           Q(sum(v for s,v in common.items() if s>l),sum(common.values()))]
    for a,b in zip(got,REFERENCE[name][2:]):
        assert abs(a/Q(b)-1)<Q(1,10**10)
    print(name,'cutoffs and published sizes/misses verified',len(common),round(time.process_time()-start,3))


if __name__=='__main__':
    assert __debug__
    mode, = sys.argv[1:]
    if mode=='check':
        check()
    else:
        assert mode in REFERENCE
        control(mode)
