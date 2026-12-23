"""E2414. No source access. Score only supplied admitted tokens."""
import sys,math,random
from collections import Counter,defaultdict
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import paragraph_distance as p
D=('earlier','later')

def neighbor(a,b):
    if len(a)==len(b):
        return sum(x!=y for x,y in zip(a,b))==1
    if len(a)<len(b):
        a,b=b,a
    if len(a)!=len(b)+1:
        return False
    i=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),len(b))
    return a[i+1:]==b[i:]

def totals(win,bank,near=False):
    out=defaultdict(lambda:defaultdict(list))
    for t in win:
        d,_=p.orient(t)
        c=t[2]
        a,b=(t[0],t[4]) if d=='earlier' else (t[4],t[0])
        center=Counter(bank[c.view,c.key])
        cells=[]
        for x in a,b:
            flank=Counter(bank[x.view,x.key])
            hit=sum(i*j for u,i in center.items() for v,j in flank.items() if neighbor(u,v)) if near else sum(center[u]*j for u,j in flank.items())
            n=len(c.ids)*len(x.ids)
            assert n==center.total()*flank.total() and n>=4
            cells.extend((hit,n))
        out[c.sheet][d].append(cells)
    data={}
    for h,v in sorted(out.items()):
        data[h]={}
        for d,z in v.items():
            a,b,c,e=map(sum,zip(*z))
            u,w=[sum(F(r[i]*1000,r[i+1]) for r in z)/len(z) for i in (0,2)]
            data[h][d]=dict(windows=len(z),hits=[a,c],offers=[b,e],same=u,across=w,delta=u-w)
    return data

def combined(mm):
    return None if None in mm else sum(mm)/len(mm)

def show(x):
    return None if x is None else float(x)

def score(win,bank,near=False,detail=True,boot=False):
    data=totals(win,bank,near)
    overall={}
    sums={}
    for d in D:
        z=[v[d] for v in data.values() if d in v]
        sums[d]=sum((r['delta'] for r in z),F())
        if not z:
            overall[d]=None
            continue
        hh,nn=[list(map(sum,zip(*(v[k] for v in z)))) for k in ('hits','offers')]
        overall[d]=dict(sheets=len(z),windows=sum(r['windows'] for r in z),
                         hits=hh,offers=nn,same=sum(r['same'] for r in z)/len(z),
                         across=sum(r['across'] for r in z)/len(z),delta=sums[d]/len(z))
    def sub(h=None):
        m=[]
        for d in D:
            r=data.get(h,{}).get(d)
            n=0 if not overall[d] else overall[d]['sheets']-int(r is not None)
            m.append((sums[d]-(r['delta'] if r else 0))/n if n else None)
        return m+[combined(m)]
    drops={h:sub(h) for h in data}
    exact=sub()
    defined=[z[2] for z in drops.values() if z[2] is not None]
    flag=bool(exact[2] is not None and exact[2]>=1 and min(exact[:2])>0 and len(defined)==len(data) and min(defined)>0)
    answer=dict(sheets=len(data),windows=len(win),means=list(map(show,exact)),undefined=len(data)-len(defined),
                low=show(min(defined,default=None)),high=show(max(defined,default=None)))
    if not near:
        answer['call']=flag
    if detail:
        def numeric(table):
            return {d:{k:float(v) if isinstance(v,F) else v for k,v in r.items()} if r else None for d,r in table.items()}
        answer.update(by_sheet={h:numeric(v) for h,v in data.items()},drop={h:list(map(show,z)) for h,z in drops.items()},directions=numeric(overall))
        if all(overall.values()):
            answer['balanced']={k:float(sum(overall[d][k] for d in D)/2) for k in ('same','across','delta')}
            H,N=[list(map(sum,zip(*(overall[d][k] for d in D)))) for k in ('hits','offers')]
            answer['token_pooled']=dict(hits=H,offers=N,delta=1000*(H[0]/N[0]-H[1]/N[1]))
    if boot:
        # Draw sheets, keeping both directions. No redraw for an undefined mean.
        rng=random.Random(24141221)
        samples=[[],[],[]]
        val=[[float(h[d]['delta']) if d in h else None for d in D] for h in data.values()]
        for _ in range(4000):
            z=rng.choices(val,k=len(val))
            both=[]
            for i in range(2):
                x=[r[i] for r in z if r[i]!=None]
                if x:
                    samples[i].append(math.fsum(x)/len(x))
                    both.append(samples[i][-1])
            if len(both)==2:
                samples[2].append(sum(both)/2)
        def band(z):
            z.sort()
            return [len(z)]+[z[math.ceil(len(z)*q/1000)-1] for q in (25,975)] if z else [0]
        answer['ranges']=list(map(band,samples))
    return answer
