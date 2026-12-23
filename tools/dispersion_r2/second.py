"""Independent prefix/suffix and score-first calculation on original coordinates."""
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
    rows = [{o+i:v for i,v in enumerate(row)} for o,row in groups]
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


def selected(tables,K,quota,arm,track=False):
    # Opposite order. Carry exact reachable suffix totals as a bitset per sign vector.
    rem = [{(0,0,0):1}]
    steps = []
    bit = 1
    for row,points in tables:
        mu = Q(sum(x*w for x,w in row.items()),sum(row.values()))
        weights = factor(row,arm)
        choices = []
        more = {}
        for k in sorted(points):
            col = 0 if k>mu else 1 if k<mu else 2
            bit *= 2
            choices.append((k,points[k],col,bit if track else weights[k]))
            for key,totals in rem[-1].items():
                if key[col]<quota[col]:
                    a = list(key)
                    a[col] += 1
                    dest = tuple(a)
                    more[dest] = more.get(dest,0) | totals<<k
        steps.append(choices)
        rem.append(more)
    assert rem[-1].get(quota,0)>>K & 1
    # Block by remaining sign quota and score. Store attainable partial totals in a list.
    front = {quota:{0:[1]}}
    low = 0
    for choices in reversed(steps):
        rem.pop()
        dest = {}
        low2 = min(k for k,*_ in choices)+low
        length = min(K,max(sum(len(row)-1 for row,_ in tables)+low2,low2))-low2+1
        assert length>0
        for quota1,series in front.items():
            legs = []
            for k,t,col,w in choices:
                target = list(quota1)
                target[col] -= 1
                target = tuple(target)
                if target not in rem[-1]:
                    continue
                possible = rem[-1][target]
                lo = K-(possible.bit_length()-1)-k
                hi = K-((possible & -possible).bit_length()-1)-k
                legs.append((k,t,w,lo,hi,dest.setdefault(target,{})))
            for j,vector in series.items():
                live = [(h,m) for h,m in enumerate(vector,low) if m]
                if not live:
                    continue
                for k,t,w,lo,hi,d in legs:
                    if live[0][0]>hi or live[-1][0]<lo:
                        continue
                    if j+t not in d:
                        d[j+t] = [0]*length
                    a = d[j+t]
                    shift = k-low2
                    if track:
                        for h,m in live:
                            if lo<=h<=hi:
                                a[h+shift] |= m|w
                    else:
                        for h,m in live:
                            if lo<=h<=hi:
                                a[h+shift] += m*w
        assert length*sum(map(len,dest.values()))<=1300000
        front,low = dest,low2
    return {j:a[K-low] for j,a in front[(0,0,0)].items() if a[K-low]}


def check(panels,K,signs):
    tables,_ = marginals(panels,K)
    variable = [(r,p) for r,p in tables if len(r)>1]
    goal = K-sum(min(r) for r,p in tables if len(r)==1)
    reach = selected(variable,goal,signs,None,True)
    laws = []
    for arm in (None,(1,16),(2,8)):
        full = mass(variable,goal,arm)
        part = selected(variable,goal,signs,arm)
        z = sum(full.values())
        laws.append(tuple({j:Q(n,z) for j,n in h.items()} for h in (full,part)))
    return laws,reach,[len(p) for r,p in variable]
