"""All literal pairs. No held answer argument."""
from collections import Counter,defaultdict
from string import ascii_lowercase
from math import fsum
from random import Random

ABC=ascii_lowercase.replace('w','')
ENDS=tuple(a+b for a in ABC for b in ABC)
IX={x:i for i,x in enumerate(ENDS)}
ALL=range(625)

def contexts(x):
    return [(),x[-1:],x[-2:],x[-3:],(len(x),x[0],x[-2:])]

def learn(tokens):
    n=defaultdict(Counter)
    book=defaultdict(set)
    for t in tokens:
        assert len(t)>=5 and set(t)<=set(ABC)
        x=t[:-2]
        e=IX[t[-2:]]
        book[x].add(e)
        for tag in contexts(x):n[tag][e]+=1
    by=defaultdict(list)
    for z in sorted(book):by[z[-2:]].append(z)
    return n,book,by

def checks(v,s):
    assert len(v)==625 and abs(fsum(v)-1)<1e-12
    assert all(v[i]==0 if i in s else 0<v[i]<=1 for i in ALL)

def votes(D,bits):
    # D entries contain original degree and remaining support. No donor identifiers.
    total=len(D)+bits.bit_count()
    u=defaultdict(float)
    for i,(_,a) in enumerate(D):
        c=(1+((bits>>i)&1))/(len(a)*total)
        for e in a:u[e]+=c
    assert not D or abs(fsum(u.values())-1)<1e-12
    return dict(u)

def mix(F,u):
    return [(v+u.get(i,0))*.5 for i,v in enumerate(F)] if u else F[:]

def forecast(fit,x):
    n,book,by=fit
    S=book[x]
    assert S and len(S)<625
    prior=n[()]
    F=[(prior[e]+1)/(prior.total()+625) for e in ALL]
    for tag in contexts(x)[1:]:
        c=n[tag]
        den=c.total()+16
        F=[(c[e]+16*F[e])/den for e in ALL]
    norm=fsum(F[e] for e in ALL if e not in S)
    F=[0. if e in S else F[e]/norm for e in ALL]
    D=[]
    empty=0
    for z in by[x[-2:]]:
        if z==x:continue
        T=book[z]
        if T-S:D.append([len(T),sorted(T-S)])
        else:empty+=1
    b=sum(1<<i for i,(k,a) in enumerate(D) if k>len(a))
    p=mix(F,votes(D,0))
    q=mix(F,votes(D,b))
    for v in F,p,q:checks(v,S)
    tv=.5*fsum(abs(x-y) for x,y in zip(p,q))
    assert tv<=(3-2*2**.5)/2+1e-12
    return dict(F=F,p=p,q=q,D=D,b=b,S=sorted(S),empty=empty,tv=tv)

def groups(D,family):
    assert family in ('T','A')
    cells=defaultdict(list)
    for i,(k,a) in enumerate(D):cells[k if family=='T' else len(a)].append(i)
    return cells

def movable(d,family):
    return sum(len(v) for v in groups(d['D'],family).values()
               if len({(d['b']>>i)&1 for i in v})==2)

def controls(d,key):
    D,b=d['D'],d['b']
    result={}
    for family in 'TA':
        cells=groups(D,family)
        free={k:v for k,v in cells.items() if len({(b>>i)&1 for i in v})==2}
        draws=[]
        for j in range(99):
            bits=b
            for k,v in free.items():
                r=Random(f'ends/20261221/{key}/{family}/{k}/{j}')
                z=[(b>>i)&1 for i in v]
                r.shuffle(z)
                for i,h in zip(v,z):
                    if h!=((bits>>i)&1):bits^=1<<i
            assert bits.bit_count()==b.bit_count()
            draws.append(bits)
        result[family]=draws
    return result
