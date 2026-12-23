"""Only public rounded totals, binary tables and invented groups."""
from itertools import combinations_with_replacement, product
from fractions import Fraction as F
from math import comb
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from bounds import anonymous, bound, grid, guarantees, ordinary, worst_allocation


def counts(n):
    for a in range(n+1):
        for b in range(n-a+1):
            for c in range(n-a-b+1):
                yield a,b,c,n-a-b-c


def centered(r):
    a,b,c,d = r  # 00 01 10 11
    return d-F((b+d)*(c+d),sum(r)) if sum(r) else F()


def exhaustive():
    seen = negative = emptied = singleton = 0
    for n in range(1,13):
        for row in counts(n):
            d = centered(row)
            for left in product(*(range(x+1) for x in row)):
                seen += 1
                t = n-sum(left)
                kept = centered(left)
                loss = d-kept
                negative += d < 0
                emptied += t == n
                singleton += n-t == 1
                # Slack as a function of x=2z. Test the whole interval.
                a = F(n,4)+kept
                b = t-loss
                assert a >= 0 and b >= 0 and a-t+b >= 0
                if 0 < t < 2*a:
                    assert 4*a*b >= t*t
                assert abs(loss) <= ordinary(n,t)
                if t and t < n:
                    u = F(abs(left[3]-left[0]),n-t)
                    w = F(abs((row[3]-left[3])-(row[0]-left[0])),t)
                    assert 4*loss <= t*(1-w*w)+F(t*(n-t),n)*(u+w)**2
                    assert -4*kept <= (n-t)*(1-u)**2
    assert seen == comb(20,8)-1
    print('all tables, negative, exhausted, singleton kept',seen,negative,emptied,singleton)


def group(row, spare):
    # Spare counts any matches, including those not charged a deletion.
    n = sum(map(sum,row))
    d = sum(map(centered,row))
    possible = {0:{F()}}
    for r in row:
        a,b,c,e = r
        assert 0 < b+e < sum(r) and 0 < c+e < sum(r)
        nxt = {}
        for left in product(*(range(x+1) for x in r)):
            for t,prev in possible.items():
                k = t+sum(r)-sum(left)
                if k <= spare:
                    nxt.setdefault(k,set()).update(x+centered(left) for x in prev)
        possible = nxt
    return (n,d,spare),len(row),sorted(set.union(*possible.values()))


def verify_layout(layout):
    groups,s,values = zip(*layout)
    answer = guarantees(groups,sum(s))
    total,omission,count = answer
    local,losses = [],[]
    for n,d,m in groups:
        t = min(n,m)
        z = (F(i,200) for i in range(101))
        cost = min((4*h*h*d+(1-2*h)*t+h*h*n)/(1+4*h*h) for h in z)
        assert cost == grid(n,t,d)
        local.append(d-min(cost,ordinary(n,t)))
        losses.append((n,t,min(cost,ordinary(n,t))))
    assert min(sum(local[:i]+local[i+1:]) for i in range(len(local))) == omission
    assert count == sum(x>0 for x in local)
    # Exhaust allocation, using the same mathematical cost via a separate formula.
    allocations = product(*(range(1,n//2+1) for n,t,cost in losses))
    options = []
    for allocation in allocations:
        if sum(allocation) != sum(s):
            continue
        proposal = F()
        for k,(n,t,cost) in zip(allocation,losses):
            u = n-2*(k-min(k,t))
            p = min(F(t,u),F(1,2)) if u else 0
            proposal += min(cost,u*p*(1-p))
        options.append(proposal)
    assert max(options) == worst_allocation(losses,sum(s))
    assert total >= sum(local)
    assert answer == guarantees(((0,F(),50),*groups),sum(s))
    hits = 0
    for after in product(*values):
        hits += 1
        assert all(a>=b for a,b in zip(after,local))
        assert sum(after) >= total
        assert min(sum(after)-x for x in after) >= omission
        assert sum(x>0 for x in after) >= count
    return hits


def groups_check():
    p,m,e = (1,0,0,1),(0,1,1,0),(1,1,1,1)
    arms = [group(*pair) for pair in (
        ([p],0),([p],1),([p],7),([m],0),([m],2),([e],2),
        ([p,p],1),([p,m],2),([e,p],3),([(4,1,1,1)],1),
        ([(2,0,0,4),p,p],3),([(2,1,2,3)],4))]
    layouts = hits = 0
    for k in (2,3):
        for layout in combinations_with_replacement(arms,k):
            hits += verify_layout(layout)
            layouts += 1
    # Positive sum alone, majority alone, omission alone, zero/tied floors.
    pos,neg,zero = (2,F(1,2),0),(2,F(-1,2),0),(4,F(),0)
    assert guarantees((pos,zero,zero),3) == (F(1,2),0,1)
    assert guarantees((pos,pos,neg),3) == (F(1,2),0,2)
    assert guarantees((pos,pos,zero,zero),4) == (1,F(1,2),2)
    assert not anonymous((pos,pos,zero,zero),4)['majority']
    assert guarantees((neg,neg),2) == (-1,F(-1,2),0)
    # The refinement can rescue omission, but never change positive group status.
    full = (4,F(1),0)
    mixed = (full,full,pos,(4,F(-1),2))
    assert guarantees(mixed,4) == (F(3,2),F(1,2),3)
    baseline = [d-ordinary(n,m) for n,d,m in mixed]
    assert sum(baseline)-max(baseline) == F(-1,2)
    for n in range(2,11):
        for t in range(n+1):
            for d in (F(-n,4),F(),ordinary(n,t),F(n,4)):
                assert (d > bound(n,t,d)) == (d > ordinary(n,t))
    # A positive D need not guarantee positivity. The bound may certify less
    # than actual minimum after a discrete deletion.
    assert guarantees(((2,F(1,2),1),zero),2)[2] == 0
    assert bound(4,2,F(-1)) == 0 < ordinary(4,2)
    print('group layouts and joint residual choices',layouts,hits)


def public_check():
    for w,n,s,m,d0 in [('ZL',420,94,46,'42.840705'),('IT',1598,273,220,'132.778870')]:
        d = F(d0)-F(1,2000000)
        def remaining(t):
            return d-min(ordinary(n,t,s),grid(n,t,d))
        k = next(i for i in range(n+1) if remaining(i)<=0)
        assert k == (51 if w=='ZL' else 150)
        print(w, k, 'grid loss at low D',float(grid(n,m,d)),
              'combined lower',float(remaining(m)))


if __name__ == '__main__':
    assert __debug__
    exhaustive()
    groups_check()
    public_check()
