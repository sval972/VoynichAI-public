"""Exact arithmetic. Group names and witness metadata never enter this module."""
from fractions import Fraction as F


def require(condition):
    if not condition:
        raise ValueError


def ordinary(n, t, s=0):
    size = n - 2*max(s-t, 0)
    require(0 <= t <= size and 0 <= 2*s <= n)
    if not t:
        return F()
    return F(t*(size-t), size) if 2*t <= size else F(size, 4)


def grid(n, t, d):
    # z=i/200. Multiply through by 40000, converting the exact D only once.
    a, b = d.numerator, d.denominator
    return min(F(i*i*(4*a+n*b)+(40000-400*i)*t*b, (40000+4*i*i)*b)
               for i in range(101))


def bound(n, t, d):
    return min(ordinary(n,t), grid(n,t,d))


def worst_allocation(rows, s):
    # rows = (N, T, certified upper limit on loss without using S).
    require(len(rows) <= s <= sum(n//2 for n,t,cap in rows))
    best = {0:F()}
    room = sum(n//2 for n,t,cap in rows)
    for i,(n,t,cap) in enumerate(rows):
        room -= n//2
        later = len(rows)-i-1
        costs = [min(cap, ordinary(n,t,k)) for k in range(1,min(n//2,s)+1)]
        nxt = {}
        for done,val in best.items():
            for k in range(max(1,s-room-done),min(len(costs),s-done-later)+1):
                trial = val + costs[k-1]
                if trial > nxt.get(done+k,-1):
                    nxt[done+k] = trial
        best = nxt
    return best[s]


def guarantees(groups, strata):
    # (variable slots, exact original excess, same-order matches including spare).
    require(len(groups) > 0 and type(strata) is int)
    rows, residuals = [], []
    n_total = matches = 0
    d_total = F()
    for n,d,m in groups:
        require(type(n) is int and (n == 0 or n >= 2) and type(d) is F and
                4*abs(d) <= n and type(m) is int and m >= 0)
        n_total += n
        matches += m
        d_total += d
        if n:
            t = min(n,m)
            cost = bound(n,t,d)
            rows.append((n,t,cost))
            residuals.append(d-cost)
    require(len(rows) >= 2)
    combined = sum(residuals)
    pooled_loss = ordinary(n_total,min(n_total,matches),strata)
    allocated = worst_allocation(rows,strata)
    total = max(d_total-pooled_loss, combined, d_total-allocated)
    omit = combined-max(residuals)
    count = sum(x > 0 for x in residuals)
    return total, omit, count


def display(x):
    # Always round down. The exact sign is tested separately.
    i = x*10**6 // 1
    return ('-' if i < 0 else '') + str(abs(i)//10**6) + '.' + str(abs(i)%10**6).zfill(6)


def anonymous(groups, strata):
    total, omit, count = guarantees(groups,strata)
    v = sum(n>0 for n,d,m in groups)
    return dict(total_floor=display(total), total_positive=total>0,
                omission_floor=display(omit), omission_positive=omit>0,
                guaranteed=count, originally_positive=sum(d>0 for n,d,m in groups),
                variable_groups=v, majority=2*count>v)
