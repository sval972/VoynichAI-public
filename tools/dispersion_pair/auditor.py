"""Prefix and suffix convolution on actual coordinates. No producer imports."""
from collections import Counter
from fractions import Fraction as Q
from math import lcm


def extend(poly,row):
    out = Counter()
    for k,n in row.items():
        for i,m in poly.items():
            out[k+i] += n*m
    return out


def marginals(groups,K):
    # Unshifted coordinates, products on each side of the omitted group.
    rows = [{o+i:v for i,v in enumerate(row)} for o,row,x in groups]
    marg = []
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
        if len(row)>1:
            marg.append({k:(Q(counts[k],total),s) for k,s in points.items()})
        tables.append((row,points))
        suffix = extend(suffix,row)
    assert suffix==prefix[-1]
    return tables[::-1],tuple(marg[::-1])


def factor(row,wide):
    if not wide:
        return row
    # Mixture of two separately normalized laws, then clear denominators.
    low,high = wide
    a,b = [{k:n*r**(k-min(row)) for k,n in row.items()} for r in (low,high)]
    mass = {k:(Q(a[k],sum(a.values()))+Q(b[k],sum(b.values())))/2 for k in row}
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



def audit(panels,total):
    tables,marg = marginals(panels,total)
    J = sum(pts[value] for (r,pts),(_,_,value) in zip(tables,panels,strict=True))
    distributions = []
    for rates in (None,(1,16),(2,8)):
        counts = mass(tables,total,rates)
        assert J in counts
        size = sum(counts.values())
        distributions.append({k:Q(v,size) for k,v in counts.items()})
    upper = tails(distributions[0],True)[J]
    lower = tails(distributions[1],False)[J]
    return marg,tuple(distributions),J,(upper,lower),(upper<=Q(1,20),lower<=Q(1,20))
