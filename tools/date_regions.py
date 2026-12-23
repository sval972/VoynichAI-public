"""E-F. Deterministic invented calendars. No external inputs."""
from bisect import bisect_left
from collections import Counter
from decimal import Decimal as D, localcontext
from functools import lru_cache
from itertools import product,groupby
from math import exp,sqrt,fsum
from pathlib import Path
import sys

DEST=Path(__file__).resolve().parents[1]/'reports/material_date'
GRID=range(101)
SHAPES=('slope','reverse','plateau','flat')
LEVELS=(68,95)
METHODS=('tails','density','shortest')


def need(ok):
    if not ok:
        raise AssertionError


def row(*v):
    return '\t'.join(map(str,v))


def run(compute,check):
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode)
    mode,=sys.argv[1:]
    need(mode in ('test','save','check'))
    check()
    if mode!='test':
        results=compute()
        for name,lines in results.items():
            path=DEST/name
            text='\n'.join(lines)+'\n'
            if mode=='save':
                with path.open('x',encoding='ascii',newline='\n') as f:
                    f.write(text)
            else:
                need(path.read_text(encoding='ascii')==text)
            print(name,len(lines)-1)
    print(mode,'OK')


def model(shape,t,step):
    u={'slope':100-t,'reverse':20+abs(t-50),
       'plateau':50+max(0,30-t)-max(0,t-70),'flat':50}[shape]
    return u,4 if step and t>=50 else 1


def integral(values):
    pairs=[v.as_integer_ratio() for v in values]
    from math import lcm
    d=lcm(*(b for a,b in pairs))
    return [a*(d//b) for a,b in pairs]


@lru_cache(None)
def weight(v,k):
    def make(d):
        with localcontext() as c:
            c.prec=d
            return (-D(k)/(2*v)).exp()/D(v).sqrt()
    with localcontext() as c:
        c.prec=50
        ans=+make(75)
        need(+make(92)==ans)
    return ans


def law(shape,y,s,step):
    pairs=[]
    for t in GRID:
        m,r=model(shape,t,step)
        pairs.append((s*s+r*r,(y-m)**2))
    w=integral([weight(*p) for p in pairs])
    need(len(set(pairs))==len(set(w)))
    direct=[exp(-k/(2*v))/sqrt(v) for v,k in pairs]
    z=sum(w)
    need(fsum(abs(p/z-d/fsum(direct)) for p,d in zip(w,direct))<1e-12)
    return w


def regions(w,q):
    z=sum(w)
    prefix=[0]
    for v in w:
        prefix.append(prefix[-1]+v)
    target=(q*z+99)//100
    def cross(x):
        return bisect_left(prefix,(x*z+199)//200)-1
    lo,hi=cross(100-q),cross(100+q)
    total=0
    for cut in sorted(w,reverse=True):
        total+=cut
        if total>=target:
            break
    hp=tuple(i for i,v in enumerate(w) if v>=cut)
    ends=[]
    j=0
    best=len(w)+1
    for i in range(len(w)):
        while j<len(w) and prefix[j]-prefix[i]<target:
            j+=1
        if prefix[j]-prefix[i]<target:
            break
        if j-i<best:
            best=j-i
            ends=[]
        if j-i==best:
            ends.append((i,j))
    return {'tails':[tuple(range(lo,hi+1))],'density':[hp],
            'shortest':[tuple(range(i,j)) for i,j in ends]}


def brute(w,q):
    # Deliberately independent (quadratic). Rescale positions via their ordering.
    z=sum(w)
    low=next(i for i in range(len(w)) if 200*sum(w[:i+1])>=(100-q)*z)
    high=next(i for i in range(len(w)) if 200*sum(w[:i+1])>=(100+q)*z)
    hp=tuple(i for i,x in enumerate(w) if 100*sum(y for y in w if y>x)<q*z)
    for n in range(1,len(w)+1):
        valid=[tuple(range(i,i+n)) for i in range(len(w)-n+1)
               if 100*sum(w[i:i+n])>=q*z]
        if valid:
            return {'tails':[tuple(range(low,high+1))],'density':[hp],'shortest':valid}


def spans(s):
    out=[]
    for _,g in groupby(enumerate(s),key=lambda x:x[1]-x[0]):
        v=[y for _,y in g]
        out.append((v[0],v[-1]))
    return out


def desc(w,s):
    parts=spans(s)
    mass=sum(w[i] for i in s)
    gap=sum(w[s[0]:s[-1]+1])-mass
    return (';'.join(f'{i}-{j}' for i,j in parts),len(parts),len(s),len(s)-len(parts),
            s[-1]-s[0]+1,s[-1]-s[0],mass/sum(w),gap/sum(w))


def tv(w,u):
    z,y=sum(w),sum(u)
    return sum(abs(x*y-v*z) for x,v in zip(w,u,strict=True))/(2*z*y)


def tests():
    for n in range(1,7):
        for w in product(range(1,4),repeat=n):
            for q in (*LEVELS,50):
                res=regions(w,q)
                need(res==brute(w,q)==regions([3*x for x in w],q))
                rev=regions(w[::-1],q)
                for key in METHODS:
                    flip=[tuple(n-1-t for t in reversed(s)) for s in reversed(rev[key])]
                    if key!='tails' or all(200*sum(w[:i]) not in ((100-q)*sum(w),(100+q)*sum(w)) for i in range(n)):
                        need(res[key]==flip)
                for s in res['shortest']:
                    # On a sparse rescaled grid count grid points, preserve order.
                    need((7*s[-1]+2)-(7*s[0]+2)==7*(len(s)-1))
    need(regions([68,1,1,30],68)['density']==[(0,)])
    need(regions([10**19,10**19+1],50)['density']==[(1,)])
    need(regions([16,68,16],68)['tails']==[(0,1)])
    need(regions([1]*5,68)['density']==[tuple(range(5))])
    need(regions([1,1,98],95)['shortest']==[(2,)])
    z=[4,64,3,2,27]
    need(regions(z,68)['shortest']==[(0,1)] and regions(z,95)['shortest']==[(1,2,3,4)])
    # Affine labels leave all shortest spans (and their ties) unchanged.
    for p in ([1,1,1,1,1],z,[16,68,16]):
        years=[7*j+2 for j in range(len(p))]
        for q in LEVELS:
            candidates=[(years[j]-years[i],tuple(range(i,j+1))) for i in range(len(p))
                        for j in range(i,len(p)) if 100*sum(p[i:j+1])>=q*sum(p)]
            need([v for d,v in candidates if d==min(candidates)[0]]==regions(p,q)['shortest'])
    for shape in SHAPES:
        w=law(shape,40,5,0)
        if shape in ('reverse','flat'):
            need(w==w[::-1])


def compute():
    details=['shape\ty\ts\tstep\tlevel\tmethod\talternative\ttied_count\tintervals\tpieces\tpoints\tdistance_sum\thull_points\thull_distance\tmass\tgap_mass']
    changes=['shape\ty\ts\tlevel\tmethod\tTV\tintersection\tunion\tcomponents_before\tcomponents_after\tmass_old_span_before\tmass_old_span_after\tspan_changed\tchanged_within_0.01']
    nesting=['shape\ty\ts\tstep\tmethod\tall_pairs\tnested_pairs\tearliest_nested']
    summary=[]
    for shape,y,s in product(SHAPES,range(30,71,10),(2,5)):
        laws=[law(shape,y,s,step) for step in (0,1)]
        store={}
        for step,w in enumerate(laws):
            for q in LEVELS:
                r=regions(w,q)
                need(r==brute(w,q))
                for k,sets in r.items():
                    store[step,q,k]=sets
                    for j,sel in enumerate(sets):
                        d=desc(w,sel)
                        need(d[-2]+1e-15>=q/100)
                        details.append(row(shape,y,s,step,q,k,j+1,len(sets),*d))
                        if j==0:
                            summary.append((shape,q,k,step,len(sets),d))
            for k in METHODS:
                a,b=store[step,68,k],store[step,95,k]
                z=sum(set(l)<=set(h) for l,h in product(a,b))
                nested=int(set(a[0])<=set(b[0]))
                if k!='shortest':
                    need(z==1)
                nesting.append(row(shape,y,s,step,k,len(a)*len(b),z,nested))
        for k,q in product(METHODS,LEVELS):
            a,b=(store[i,q,k][0] for i in (0,1))
            before,after=[sum(w[a[0]:a[-1]+1])/sum(w) for w in laws]
            change=int((a[0],a[-1])!=(b[0],b[-1]))
            changes.append(row(shape,y,s,q,k,tv(*laws),len(set(a)&set(b)),len(set(a)|set(b)),
                               len(spans(a)),len(spans(b)),before,after,change,int(change and abs(before-after)<=.01)))
    lines=['level\tmethod\tn\tmulti\ttied\tminPoints\tmaxPoints\tminMass\tmaxMass\tmaxGap']
    for q,k in product(LEVELS,METHODS):
        part=[(cnt,d) for _,l,m,_,cnt,d in summary if q==l and k==m]
        lines.append(row(q,k,len(part),sum(d[1]>1 for cnt,d in part),sum(cnt>1 for cnt,d in part),
                         min(d[2] for cnt,d in part),max(d[2] for cnt,d in part),
                         min(d[-2] for cnt,d in part),max(d[-2] for cnt,d in part),max(d[-1] for cnt,d in part)))
    return {'regions.tsv':details,'overlap.tsv':changes,'nesting.tsv':nesting,'region_summary.tsv':lines}


if __name__=='__main__':
    run(compute,tests)
