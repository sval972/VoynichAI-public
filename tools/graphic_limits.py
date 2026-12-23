"""E–H. Public counts and finite inventions. No raw records."""
from fractions import Fraction as F
from collections import Counter
from itertools import combinations, combinations_with_replacement, permutations, product
from functools import lru_cache
import sys

def dot(p,q):
    assert sum(p.values())==sum(q.values())==1 and min(*p.values(),*q.values())>=0
    return sum(v*q.get(k,0) for k,v in p.items())

def vertices(s,cap):
    assert 0<cap<=1 and len(s)*cap>=1
    q,r=divmod(F(1),cap)
    return [dict(zip(s,v)) for v in set(permutations([cap]*q+([r] if r else [])+
                                      [0]*(len(s)-q-int(bool(r)))))]

def bounds(a,b,c):
    z=[dot(p,q) for p in vertices(a,c) for q in vertices(b,c)]
    return min(z),max(z)

def chance():
    for n in range(1,6):
        for m in range(1,6):
            for h in range(min(n,m)+1):
                a=range(n)
                b=range(n-h,n-h+m)
                assert dot({j:F(1,n) for j in a},{j:F(1,m) for j in b})==F(h,n*m)
    a,b=(1,2,3),(2,3,4)
    p,q=dict(zip(a,[F(1,2),F(1,3),F(1,6)])),dict(zip(b,[F(1,5),F(3,5),F(1,5)]))
    assert dot(p,q)==F(1,6)
    for cap in (F(1,3),F(2,5),F(1,2),F(2,3),F(1)):
        lo,hi=bounds(a,b,cap)
        den=30
        weights=[z for z in product(range(int(den*cap)+1),repeat=3) if sum(z)==den]
        z=[p[1]*q[0]+p[2]*q[1] for p in weights for q in weights]
        assert (lo,hi)==(F(min(z),den**2),F(max(z),den**2))
        print('cap',cap,'range',lo,hi)
    assert 143+28+8==179 and 179+209==388 and 143+154==297
    assert F(143,388)<F(143,297)<F(143,179)<F(143,171)
    assert dot({2:F(1)},{2:F(1)})==1 and dot({1:F(1)},{2:F(1)})==0

def opt(a,b,k):
    """Exactly k pairs. Return a set of pair sets, not counts of DP paths."""
    if a is None or b is None:return None
    @lru_cache(None)
    def rec(i,j,n):
        if not n:return (0,0),{()}
        if min(i,j)<n:return None
        options=[rec(i-1,j,n),rec(i,j-1,n)]
        (c,t),paths=rec(i-1,j-1,n-1)
        d=abs(a[i-1]-b[j-1])
        options.append(((c+int(not d),t-d),{p+((i-1,j-1),) for p in paths}))
        best=max(z[0] for z in options if z)
        return best,set.union(*(z[1] for z in options if z and z[0]==best))
    return rec(len(a),len(b),k)

def direct(a,b,k):
    if a is None or b is None:return None
    scores={}
    for I in combinations(range(len(a)),k):
        for J in combinations(range(len(b)),k):
            pairs=tuple(zip(I,J))
            scores[pairs]=sum(a[i]==b[j] for i,j in pairs),-sum(abs(a[i]-b[j]) for i,j in pairs)
    if not scores:return None
    high=max(scores.values())
    return high,{p for p,c in scores.items() if c==high}

def must(paths):
    return set.intersection(*map(set,paths))

def mult():
    pool=[z for n in range(5) for z in combinations_with_replacement((1,2,3),n)]
    count=amb=forced=0
    for a,b in product(pool,repeat=2):
        same=(Counter(a)&Counter(b)).total()
        for k in range(min(len(a),len(b))+1):
            x=opt(a,b,k)
            assert x==direct(a,b,k)
            if k==same:assert x[0]==(same,0)
            count+=1
            amb+=len(x[1])>1
            forced+=len(must(x[1]))
    assert opt(None,(),0) is None and opt((),(),0)==((0,0),{()})
    print('enumerated',count,'ambiguous',amb,'compulsory links',forced)
    for a,b in [((1,2,3,4),(2,3,4)),((1,3),(2,)),((1,2,3),(2,3,4)),((1,1,3),(1,3))]:
        k=min(len(a),len(b))
        for n in sorted({k,(Counter(a)&Counter(b)).total()}):
            score,paths=opt(a,b,n)
            print(a,b,n,score,sorted(paths),sorted(must(paths)))
    for n in range(2,11):
        a=tuple(range(n))
        b=a[1:]
        assert all(x!=y for x,y in zip(a,b))
        assert opt(a,b,n-1)[0]==opt(b,a,n-1)[0]==(n-1,0)

def layout(n,x,S):
    assert 0<x<n and x in S
    l=1+sum(j<x for j in S)
    w=len(S)+1
    return F(x,n),F(x-1,n-2),l,w-l,F(l,w),F(x,n-x)

def propagation():
    tested=0
    for n in range(3,11):
        allg=set(range(1,n))
        for x in allg:
            for bits in product((0,1),repeat=n-2):
                S={x}|{i for i,t in zip(sorted(allg-{x}),bits) if t}
                a,b,l,r,f,h=layout(n,x,S)
                w=l+r
                for j in allg-{x}:
                    # Flip an ordinary separator only.
                    u,v,L,R,Fnew,H=layout(n,x,S^{j})
                    assert (a,b,h)==(u,v,H)
                    assert abs(l-L)+abs(r-R)==1
                    delta=1 if j not in S else -1
                    assert abs(f-Fnew)==F(r if j<x else l,w*(w+delta))
                    # Change the marked gap, preserving the other ordinary separators.
                    U,V,L,R,G,J=layout(n,j,(S-{x})|{j})
                    steps=abs(x-j)
                    assert abs(U-a)==F(steps,n) and abs(V-b)==F(steps,n-2)
                    assert abs(J-h)==F(n*steps,(n-j)*(n-x))
                    assert abs(l-L)==sum(min(x,j)<=t<max(x,j) for t in S-{x})
                    assert abs(r-R)==sum(min(x,j)<t<=max(x,j) for t in S-{x})
                    if j in S:
                        assert abs(l-L)+abs(r-R)<=2*steps-1
                    else:
                        assert abs(l-L)==abs(r-R)<=steps-1
                    assert abs(r-R)<=steps and abs(l-L)<=steps
                    tested+=1
    print('ordered edits',tested)
    print('same coordinate',layout(8,4,{4,6}),layout(8,4,{1,2,4,6}))
if __name__=='__main__':
    assert sys.flags.isolated and __debug__
    chance()
    mult()
    propagation()
