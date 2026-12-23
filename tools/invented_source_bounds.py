"""Retrospective arithmetic. Four cells in order 00,10,01,11. No files or APIs."""
from fractions import Fraction as F
from itertools import product
from math import ceil, floor

# Agreement size and q positives. Other columns from E1445, E1109, E1449 reports.
AGREE = 3909,770
PUBLIC = {
    'ZL': (1086,1007,181,5000,728,4995,1028,478,242,184),
    'IT': (8736,8017,1309,12676,1600,12645,3543,1593,640,475)
}


def odds(N):
    d,x,b,a = N
    return F(d*a,x*b)


def span(N,S):
    terms = [F(x,s) for x,s in zip(N,S,strict=True)]
    return max(terms)/min(terms)


def bounds(n,S,qs,js,ceiling=None,minimum=None):
    # For fixed q and joint j, X=N10 is the only free integer.
    lo = hi = best = None
    for q,j in product(qs,js):
        t,b = n-q,q-j
        if b<S[2] or j<S[3]:
            continue
        l,r = S[1],t-S[0]
        if ceiling is not None:
            l = max(l,ceil(F(j*t,j+ceiling*b)))
        if minimum is not None:
            r = min(r,floor(F(j*t,j+minimum*b)))
        if l>r:
            continue
        def cells(x):
            return t-x,x,b,j
        low = odds(cells(r))
        high = odds(cells(l))
        lo = low if lo is None else min(lo,low)
        hi = high if hi is None else max(hi,high)
        point = F(S[1]*t,S[0]+S[1])
        for x in {min(r,max(l,x)) for x in [floor(point),ceil(point)]}:
            N = cells(x)
            item = span(N,S),N
            if best is None or best>item:
                best = item
    return lo,hi,best


def verify(n,S,qs,js,answer,cap=None,minimum=None):
    # Independent integer feasibility: seek ANY strict violation of an optimum.
    # A linear constraint k*x <= b with integer coefficients clips an interval.
    low,high,opt = answer
    if opt:
        h,N = opt
        assert sum(N)==n and all(x>=s for x,s in zip(N,S))
        assert N[3] in js and sum(N[2:]) in qs and span(N,S)==h
        assert (cap is None or odds(N)<=cap) and (minimum is None or odds(N)>=minimum)
    ends = set()
    for q,j in product(qs,js):
        # Instead use D=N00, independent variable.
        def feasible(upper=None,lower=None,tighter=False):
            L,U = 0,n
            def add(k,b):
                nonlocal L,U
                if k>0:
                    U = min(U,b//k)
                elif k<0:
                    L = max(L,-((-b)//k))
                elif b<0:
                    U = -1
            a = (1,-1,0,0)
            b = (0,n-q,q-j,j)
            for i in range(4):
                add(-a[i],b[i]-S[i])
            for value,direction,strict in [(cap,1,0),(minimum,-1,0),(upper,1,1),(lower,-1,1)]:
                if value is not None:
                    u,v = value.numerator,value.denominator
                    add(direction*(j*v+(q-j)*u),direction*(n-q)*(q-j)*u-strict)
            if tighter:
                u,v = h.numerator,h.denominator
                for i,k in product(range(4),repeat=2):
                    add(a[i]*S[k]*v-a[k]*S[i]*u,b[k]*S[i]*u-b[i]*S[k]*v-1)
            return (L,U) if L<=U else None
        interval = feasible()
        if interval:
            assert opt is not None
            assert feasible(upper=low) is None and feasible(lower=high) is None
            assert feasible(tighter=True) is None
            for d in interval:
                ends.add(F(d*j,(n-q-d)*(q-j)))
    assert (not ends and opt is None) or (low in ends and high in ends)


def direct(n,S,qs,js,cap,minimum):
    ratios = []
    hs = []
    for d in range(S[0],n):
        for x in range(S[1],n-d):
            for b in range(S[2],n-d-x):
                j = n-d-x-b
                if j<S[3] or j not in js or b+j not in qs:
                    continue
                R = F(j*d,b*x)
                if (cap and R>cap) or (minimum and R<minimum):
                    continue
                keep = [F(s,m) for s,m in zip(S,(d,x,b,j))]
                ratios.append(R)
                hs.append(max(keep)/min(keep))
    return (min(ratios),max(ratios),min(hs)) if hs else (None,)*3


def check():
    cases = empty = 0
    for S in product((1,2),repeat=4):
        for n in range(sum(S),sum(S)+5):
            for qs in (range(n+1),range(1,4),range(4,n+1)):
                for js in (range(n+1),range(2,3),range(1,4)):
                    for cap,minimum in [(None,None),(F(25,16),None),(F(25,8),None),
                                        (F(25,16),F(16,25)),(F(25,8),F(32,25))]:
                        result = bounds(n,S,qs,js,cap,minimum)
                        verify(n,S,qs,js,result,cap,minimum)
                        x,y,z = result
                        assert (x,y,z[0] if z else None)==direct(n,S,qs,js,cap,minimum)
                        if z and minimum:
                            fixed_c_witness(z[1],cap*F(16,25))
                        cases += 1
                        empty += not z
    print('inventions, infeasible',cases,empty)


def fixed_c_witness(N,c):
    # For R/c in [16/25,25/16], aligned or opposed corners at ranges <=4.
    # Complement q to invert a sub-unit ratio. Local odds ratio becomes 1/c.
    R = odds(N)
    d,x,b,j = N
    flip = R<c
    if flip:
        d,x,b,j = b,j,d,x
        c = F(1,c)
    H = F(d*j,x*b)/c
    assert 1<=H<=F(25,16)
    # 00 weights 4/5,1/5. High/low A ratio 4, solve B ratio exactly.
    v = F(1,5)
    ratio = (8*H-5)/(5-2*H)
    assert 1<=ratio<=4
    A = F(5*x,8*d)
    B = F(5*b,d*(4+ratio))
    raw = [(1,A,B,c*A*B),(1,4*A,ratio*B,c*4*A*ratio*B)]
    weight = [F(d,sum(N))*w*sum(row) for row,w in zip(raw,(1-v,v))]
    assert sum(weight)==1 and min(weight)>0
    assert all(odds(row)==c for row in raw)
    result = [sum(p*F(row[i],sum(row)) for row,p in zip(raw,weight)) for i in range(4)]
    assert result==[F(a,sum(N)) for a in (d,x,b,j)]
    if flip:
        result = result[2:]+result[:2]
    assert result==[F(a,sum(N)) for a in N]


def evaluate(label,row):
    eligible,supported,positive,n_all,old,n,r,y,q,a = row
    assert AGREE[0]+eligible==n and 0<positive<supported<eligible
    assert n_all-n in (5,31)
    S = (r-y-q+a,y-a,q-a,a)
    qs = range(AGREE[1]+positive,AGREE[1]+positive+eligible-supported+1)
    js = range(old-(n_all-n),old+1)
    print(label,'q and joint',min(qs),max(qs),min(js),max(js))
    for cap in (None,F(25,16),F(25,8)):
        v = bounds(n,S,qs,js,cap)
        verify(n,S,qs,js,v,cap)
        lo,hi,(h,N) = v
        print('cap',cap,'R',lo,hi,'h',h,'witness',N,'ratio',odds(N),
              'decimals',*(round(float(x),9) for x in (lo,hi,h,odds(N))))
        if cap:
            c = cap*F(16,25)
            w = bounds(n,S,qs,js,cap,c*F(16,25))
            verify(n,S,qs,js,w,cap,c*F(16,25))
            print('fixed local',c,w)
            if w[2]:
                fixed_c_witness(w[2][1],c)


if __name__=='__main__':
    assert __debug__
    check()
    for name,args in PUBLIC.items():
        evaluate(name,args)
