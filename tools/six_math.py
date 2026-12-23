"""Six-position ordinal contrast. Pure arithmetic and fixed aggregation."""
from fractions import Fraction as F
from collections import defaultdict,Counter
import math,random
WEIGHTS=((1,-8,7),(4,4,-8),(-5,4,1))
EDGES=[(a,b,WEIGHTS[a//2][b//2]) for a in (0,2,4) for b in (1,3,5)]
FIELDS='D M h1 h3 h5 m1 m3 m5 s1 s3 s5'.split()
def count(lines):
    assert len(lines)==6
    L=min(map(len,lines))
    assert L>=9
    def same(x,y,t):
        return sum(a==b for a,b in zip(x[4:L-4],y[4+t:L-4+t],strict=True))
    z=[]
    for i,j,_ in EDGES:
        a,b=lines[i],lines[j]
        z.append([same(a,b,0),same(a,b,-1),same(a,b,1),same(b,a,-1),same(b,a,1)])
    return z
def point(raw,N):
    D=M=0
    m=[0]*3
    s=[0]*3
    for (i,j,w),(n,*v) in zip(EDGES,raw,strict=True):
        assert len(v)==4 and all(0<=t<=N for t in [n,*v])
        k=abs(i-j)//2
        D+=w*(4*n-sum(v))
        M+=w*n
        m[k]+=abs(w)*n
        s[k]+=abs(w)*sum(v)
    m=[F(x,N*a) for x,a in zip(m,(14,21,7))]
    s=[F(x,4*N*a) for x,a in zip(s,(14,21,7))]
    h=[a-b for a,b in zip(m,s)]
    d=F(D,56*N)
    assert d==h[0]-3*h[1]/2+h[2]/2
    assert F(M,14*N)==m[0]-3*m[1]/2+m[2]/2
    return [float(y) for y in (d,F(M,14*N),*h,*m,*s)]
def mean(rows):
    return [math.fsum(t)/len(t) for t in zip(*rows,strict=True)]
def flags(v,drops):
    d,m,a,b,c=v[:5]
    return dict(level=d>=.03,ordering=a>max(b,c),unshifted=m>0,stable=min(drops)>0)
def summary(rows,seed=None):
    by=defaultdict(list)
    for h,v in rows:by[h].append(v)
    sheets={h:mean(v) for h,v in sorted(by.items())}
    full=mean(list(sheets.values()))
    q=lambda h:h.split('-')[0]
    qs=sorted(set(map(q,sheets)))
    def subset(f):return mean([v for h,v in sheets.items() if f(h)])
    keep={z:subset(lambda h:q(h)==z) for z in qs}
    omit={h:subset(lambda k:k!=h) for h in sheets}
    oq={z:subset(lambda h:q(h)!=z) for z in qs}
    low=[min(v[0] for v in t.values()) for t in (omit,oq)]
    z=flags(full,low)
    out=dict(mean=full,min_drop=low,flags=z,passed=all(z.values()))
    if seed:
        rng=random.Random(seed)
        vals=[mean(rng.choices(list(sheets.values()),k=len(sheets))) for _ in range(2000)]
        ranges=[[sorted(col)[k] for k in (49,1949)] for col in zip(*vals)]
        out.update(sheets=sheets,gatherings=keep,drop_sheet=omit,drop_gathering=oq,bootstrap=ranges,
                   signs={k:[sum(y[0]>0 for y in t),sum(y[0]==0 for y in t),sum(y[0]<0 for y in t)]
                          for k,t in [('windows',[v for _,v in rows]),('sheets',list(sheets.values())),('gatherings',list(keep.values()))]})
    return out
def describe(rows):
    return dict(n=len(rows),sheets=len(set(h for h,v in rows)),mean=mean([mean([v for k,v in rows if k==h])
                         for h in sorted(set(h for h,v in rows))]))
def compute(layout,bank,retain=False):
    result=[]
    raw=[]
    for g in layout:
        b=[bank[g['page'],g['start']+i] for i in range(len(g['n']))] if len(g['n'])>=6 else []
        for i in range(len(b)-5):
            lines=b[i:i+6]
            N=min(map(len,lines))-8
            assert N==min(g['n'][i:i+6])-8>=16
            c=count(lines)
            v=point(c,N)
            result.append((g['sheet'],v))
            if retain:
                raw.append(dict(key=[g['page'],g['kind'],g['start']+i],N=N,offset=i,
                                spacing=g['spacing'][i:i+6],counts=c,values=v))
    return result,raw
