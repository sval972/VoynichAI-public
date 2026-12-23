"""Exact arithmetic on the two published E1449 support rows and inventions.
Tuples in this file always use cell order 00, 10, 01, 11. No external input.
"""
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from math import ceil

# Nonempty, unsupported, paired, novel, y, q, both.
PUBLIC = {"ZL": (4995,3488,479,1028,478,242,184),
          "IT": (12645,7178,1924,3543,1593,640,475)}


def norm(row):
    total = sum(row)
    assert total > 0
    return tuple(F(t,total) for t in row)


def ratio(row):
    o,x,y,z = row
    return F(o*z,x*y)


def context(a,b,c):
    return norm((1,a,b,c*a*b))


def mix(weights,rows):
    assert len(weights)==len(rows) and min(weights)>0
    return tuple(sum(w*x for w,x in zip(norm(weights),col)) for col in zip(*rows))


def within(R,a,b,c):
    # Compare without evaluating the radical, even for nonsquare ab.
    assert min(a,b)>=1 and c>0
    if R<=c:
        return True
    d = c*(1+a*b)-R*(a+b)
    return d>=0 and d*d>=4*(R-c)**2*a*b


def construct(target,a,b,t,c):
    # Use true mixing weights, inferred from the desired 00 contributions.
    o,x,y,_ = target
    A = x/o/(1+(a-1)*t)
    B = y/o/(1+(b-1)*t)
    rows = context(A,B,c),context(a*A,b*B,c)
    w = ((1-t)*o/rows[0][0],t*o/rows[1][0])
    assert sum(w)==1 and all(min(row)>0 and ratio(row)==c for row in rows)
    assert mix(w,rows)==target
    return w,rows


def selected(p,s):
    assert 0<min(s)<=max(s)<=1
    return norm([a*b for a,b in zip(p,s)])


def interval(ok,scale=10**8):
    lo,hi = scale,scale
    if ok(F(lo,scale)):
        return F(1),F(1)
    while not ok(F(hi,scale)):
        hi *= 2
    while hi-lo>1:
        mid = (hi+lo)//2
        if ok(F(mid,scale)):
            hi = mid
        else:
            lo = mid
    l,h = F(lo,scale),F(hi,scale)
    assert not ok(l) and ok(h)
    return l,h


def display(pair):
    return ' '.join(f'{float(z):.8f}' for z in pair)


def examine(name,public):
    n,u,p,r,Y,Q,z = public
    assert u+p+r==n
    counts = (r-Y-Q+z,Y-z,Q-z,z)
    assert sum(counts)==r and min(counts)>0
    target = norm(counts)
    R = ratio(target)
    print(name,counts,'R',R,display([R]))
    for c in (1,2):
        H = R/c
        assert H>1 and not within(R,4,4,c)
        common = interval(lambda a: within(R,a,a,c))
        assert all((a+1)**2 < 4*a*H if i==0 else (a+1)**2>=4*a*H
                   for i,a in enumerate(common))
        threshold = interval(lambda h: h*h*25>=16*H)
        print('cap',c,'a=b',display(common),'one-sided infimum',H,display([H]),
              'h',display(threshold))
        # Rational one-sided approximations to the selection frontier.
        for j,h in enumerate(threshold):
            source = norm([x*s for x,s in zip(target,(1,h,h,1))])
            assert ratio(source)*h*h==R
            assert within(ratio(source),4,4,c)==bool(j)
            keep = F(r,n)*sum(x*s for x,s in zip(target,(1,h,h,1)))
            sel = (keep,keep/h,keep/h,keep)
            assert selected(source,sel)==target and sum(x*s for x,s in zip(source,sel))==F(r,n)
            if j:
                local = ratio(source)*F(16,25)
                assert local<=c
                construct(source,4,4,F(1,5),local)
        # Choose rational ranges, near but not necessarily at the minimum.
        a = ceil(common[1])
        t = F(1,a+1)
        delta = 2*(H-1)/(a-1)
        assert 0<delta<1
        b = (1+a*delta)/(1-delta)
        assert 1<b<=a
        w,rows = construct(target,a,b,t,c)
        print('exact construction: a b t',a,b,t,'high context weight',w[1])
        if c==1:
            for row in rows:
                print('conditional y, q probabilities',row[1]+row[3],row[2]+row[3])


def test():
    # Enumerate original (not 00-weighted) mixtures, allowing unequal odds
    # and context probabilities, constant coordinates and negative association.
    grid = list(product((F(1,2),F(1),F(2)),(F(1,3),F(3)),(F(1,2),F(1),F(2))))
    tested = 0
    for trip in combinations_with_replacement(grid,3):
        rows = [context(*s) for s in trip]
        left,right,local = zip(*trip)
        a,b,c = max(left)/min(left),max(right)/min(right),max(local)
        for pi in ((1,1,1),(1,3,7),(7,3,1)):
            R = ratio(mix(pi,rows))
            assert within(R,a,b,c)
            nu = norm([w*row[0] for w,row in zip(pi,rows)])
            ea,eb = (sum(p*x for p,x in zip(nu,col)) for col in (left,right))
            assert R*ea*eb==sum(p*i*j*k for p,(i,j,k) in zip(nu,trip))
            tested += 1
    # Sharp asymmetric case, a constant coordinate, and an interior mixture.
    for a,b,t,limit in [(4,9,F(1,7),F(49,25)),(1,9,F(1,4),1),
                         (4,4,F(1,5),F(25,16)),(1,1,F(1,2),1)]:
        for c in (1,2):
            target = norm((1,2,3,6*c*limit))
            w,rows = construct(target,a,b,t,c)
            assert within(ratio(target),a,b,c)
            assert not within(ratio(target)+F(1,10**10),a,b,c)
            if a*b>1:
                assert w[1]!=t
    for h in (1,F(4,3),3):
        support = set()
        for s in product((1,F(1,h)),repeat=4):
            p = norm((7,2,5,9))
            support.add(ratio(selected(p,s))/ratio(p))
        assert max(support)==h*h and min(support)==F(1,h*h)
    # Invalid extension to zero cells via only a determinant inequality.
    rows = [(1,0,0,0),(0,0,0,1),norm((1,1,1,1))]
    assert all(x[0]*x[3]==x[1]*x[2] for x in rows)
    assert ratio(mix((1,1,1),rows))==25
    print('verified mixtures',tested)


if __name__=='__main__':
    assert __debug__
    test()
    for name,public in PUBLIC.items():
        examine(name,public)
