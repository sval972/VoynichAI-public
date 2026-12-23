"""Synthetic oracles and separate checks on the new aggregate certificates."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import editorial_conventions as c
from fractions import Fraction as F
from itertools import product
import json


def signs(U,b,equal,blocks=()):
    values=[F(d-x, n if equal else 1) for (n,d,m),x in zip(U,b)]
    z=sum(values)
    return [z]+[z-v for v in values]+[z-sum(values[i] for i in g) for g in blocks]


def by_budget(U):
    # Enumerate every binary slot rather than optimize with endpoints.
    out={}
    for mask in product((0,1),repeat=sum(m for n,d,m in U)):
        b=[]
        i=0
        for n,d,m in U:
            b.append(sum(mask[i:i+m]))
            i+=m
        out.setdefault(i-sum(mask),set()).add(tuple(m-x for (n,d,m),x in zip(U,b)))
    return out


def rates_dp(U):
    dp={0:{F(0)}}
    for n,d,m in U:
        nxt={}
        for k,S in dp.items():
            for j in range(m+1):
                nxt.setdefault(k+j,set()).update(x+F(d-j,n) for x in S)
        dp=nxt
    return dp


def tiny(U):
    z=c.ties(U)
    dp=rates_dp(U)
    M=sum(u[2] for u in U)
    for k,B in by_budget(U).items():
        scores={signs(U,b,True)[0] for b in B}
        assert dp[k]==scores and (k in z)==(0 in scores)
        for p in (None,F(0),F(1,4),F(1,2),F(3,4),F(1)):
            values={signs(U,b,True)[0]/len(U) for b in B if p is None or
                    all(abs(m*p-j)<1 for (_,d,m),j in zip(U,b))}
            e=c.envelope(U,k,p)
            assert (not values)==(e is None)
            if values:
                assert [min(values),max(values)]==[x for x,a in e]
                for x,a in e:
                    assert tuple(a) in B and signs(U,a,True)[0]/len(U)==x
        for equal,common,neg in product((False,True),repeat=3):
            V=[(n,m-d,m) for n,d,m in U] if neg else U
            for groups in ([],[[0,1],[2]] if len(U)==3 else []):
                if equal and common and groups:
                    continue
                S=[[(x<0 if neg else x>0) for x in signs(U,b,equal,groups)] for b in B]
                oracle=any(map(all,S)) if common else all(map(any,zip(*S)))
                a=c.omission(V,M-k if neg else k,equal,common,groups)
                assert (a is not None)==oracle
                if common and oracle:
                    assert sum(a)==(M-k if neg else k) and min(signs(V,a,equal,groups))>0


def fixtures():
    # Atomic slots: certain IT bit and ZL in {absent,certain,doubt}.
    for n in range(1,4):
        for slots in product(list(product([0,1],[0,1,2])),repeat=n):
            cells=[]
            for mask in product((0,1),repeat=sum(y==2 for x,y in slots)):
                it=iter(mask)
                pairs=[(x,next(it) if y==2 else y) for x,y in slots]
                vals=[pairs.count(t) for t in ((1,0),(0,1),(1,1),(0,0))]
                cells.append(vals+[vals[0]+vals[1]])
                delta=sum(x-y for x,y in pairs)
                assert delta==sum(x-(y==1) for x,y in slots)-sum(mask)
                assert sum(y-x for x,y in pairs)==-delta
            z=[1,n]+[f(col) for col in zip(*cells) for f in (min,max)]
            assert c.unit(z)==(n,sum(x-(y==1) for x,y in slots),sum(y==2 for x,y in slots))
    assert c.unit([0]*12)==(0,0,0)
    for fn,args in [(c.weights,([(0,0,0)],True)),(c.unit,([1,1]+[0]*10,)),
                    (c.unit,([0]*12,'both')),(c.unit,([1,2,0,1,0,0,0,0,1,1,0,1],))]:
        try:
            fn(*args)
        except ValueError:
            continue
        raise AssertionError('bad denominator or scope passed')
    for U in product([(1,0,0),(1,1,1),(2,0,2),(3,2,1),(4,-1,1)],repeat=3):
        tiny(U)
    # Full positive with k=1, two possible choices but no common strict survivor.
    V=[(1,1,1)]*2
    tiny(V)
    assert c.omission(V,1,False,False) and c.omission(V,1,False,True) is None
    assert c.envelope(V,1,F(0)) is None
    # Scaling and renaming of groups. Splitting a positive group changes the mean.
    V=[(10,2,0),(2,-1,0)]
    for U in (V,V[::-1],[(5,1,0),(5,1,0),V[1]],[(20,4,0),(4,-2,0)]):
        assert F(sum(d for n,d,m in U),sum(n for n,d,m in U))==F(1,12)
        assert c.envelope(U,0)[0][0]==(F(-1,30) if len(U)==3 else F(-3,20))
    assert c.envelope([(2,1,1),(2,1,2)],1)[0][0]==c.envelope([(6,3,3),(6,3,6)],3)[0][0]
    # Zero bracketed but impossible at fixed k.
    U=[(3,1,1),(2,0,1)]
    assert c.envelope(U,1)[0][0]<0 and c.envelope(U,1)[1][0]==0
    assert 0 in rates_dp([(2,1,2),(3,0,2),(4,1,1)])[2]
    U=[(2,1,2),(5,0,2)]
    assert min(rates_dp(U)[2])<0<max(rates_dp(U)[2]) and 0 not in rates_dp(U)[2]


def certificates():
    db=c.read()
    report=json.loads((c.ROOT/'editorial_audit/envelopes.json').read_text())
    for p in c.PANELS:
        for g in c.DIMS:
            r=report[p+'_'+g]
            names=r['order']
            U=[c.unit(db[p][g][v]) for v in names]
            def check(a,k):
                assert sum(a)==int(k) and len(a)==len(U)
                assert all(0<=x<=m for (_,d,m),x in zip(U,a))
            for k,a in r['equal_zero_by_k'].items():
                check(a,k)
                assert signs(U,a,True)[0]==0
            for key,T in r['rates'].items():
                frac,k=key.split('@')
                for method in ('free','rounded'):
                    for value,a in T[method]:
                        check(a,k)
                        assert F(value)==signs(U,a,True)[0]/len(U)
                        if method=='rounded':
                            assert all(abs(m*F(frac)-x)<1 for (_,d,m),x in zip(U,a))
            if g in ('sheet','gathering'):
                groups=[[i for i,nm in enumerate(names) if nm.split('-')[0]==q] for q in db[p]['gathering']]
                for tag in ('pool','mean','both_levels_pool'):
                    for direction,fn in [('last_plus',lambda S:min(S)>0),('first_minus',lambda S:max(S)<0)]:
                        if tag=='both_levels_pool' and g!='sheet':
                            continue
                        k,a=r[tag+'_'+direction]['joint']
                        if a is not None:
                            check(a,k)
                            assert fn(signs(U,a,tag=='mean',groups if tag=='both_levels_pool' else []))
                if g=='sheet':
                    for entry,key,fn in zip(r['nested_bound'],('last_attained','first_attained'),
                                             (lambda S:min(S)>0,lambda S:max(S)<0)):
                        if entry:
                            a=entry['allocation']
                            check(a,entry[key])
                            assert fn(signs(U,a,True,groups))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('debug checks required')
    fixtures()
    certificates()
    print('tiny binary enumeration, DP and saved witnesses verified')
