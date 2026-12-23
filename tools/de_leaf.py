"""Ordinal metadata only. Exact fixed-margin orientation counts with invented grades."""
import sys,math
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
from fractions import Fraction as X
sys.path.insert(0,str(Path(__file__).resolve().parent))
from de_score import rng,f
from math import comb
def field(rows,k):
    pair=defaultdict(list)
    for r in rows:pair[r['leaf']].append(r)
    eligible=defaultdict(list);loss=Counter()
    for leaf,v in pair.items():
        if len(v)!=2:loss['single']+=1;continue
        a,b=v
        assert {a['face'],b['face']}=={'r','v'} and a['sheet']==b['sheet']
        if any(a[t]!=b[t] or a[t] in (None,'','@','?') for t in ('hand','variety','split','section','davis')) or a['variety'] not in ('A','B') or a['davis'] not in list('12345'):
            loss['metadata']+=1;continue
        m=min(r[w] for r in v for w in f.W)
        if m<k:loss['words']+=1;continue
        eligible[a['sheet']].append((m,-leaf,(a['hand'],a['variety'],a['split'])))
    # Independent pair check by face key, sorted using the reverse criterion.
    sides={(r['leaf'],r['face']):r for r in rows}
    assert len(sides)==len(rows)
    found={}
    for r in sorted(rows,key=lambda r:r['leaf']):
        if r['face']!='r' or (r['leaf'],'v') not in sides:continue
        a=sides[r['leaf'],'v']
        if not all(r[t]==a[t] and r[t] not in (None,'','?','@') for t in ['hand','variety','section','split','davis']):continue
        if r['variety'] not in ['A','B'] or r['davis'] not in tuple('12345'):continue
        m=min(r['IT'],a['IT'],r['ZL'],a['ZL'])
        if m>=k and m>found.get(r['sheet'],(0,))[0]:found[r['sheet']]=(m,r['leaf'])
    assert found=={h:(max(v)[0],-max(v)[1]) for h,v in eligible.items()}
    groups=defaultdict(list)
    for h,v in eligible.items():
        m,l,t=max(v);groups['/'.join(t)].append([h,-l,m])
    return dict(loss=loss,eligible=sum(map(len,eligible.values())),sheets=len(eligible),
        ties=sum(sum(t[0]==max(v)[0] for t in v)>1 for v in eligible.values()),
        later=sum(max(v)[1]<max(t[1] for t in v) for v in eligible.values()),groups=groups)
def local(n,r):
    a=comb(n,r)
    return a, min(comb(n-1,r-1) if r else a,comb(n-1,r) if r<n else a)
def combine(states):
    a=b=1
    for n,r in states:
        c,d=local(n,r)
        a,b=a*c,min(a*d,b*c)
    return a,b
def law(sizes,x):
    # x probability for each orientation. Unavailable and concordant both contribute factor 1.
    q={(1,1):X(1)}
    for s in sizes:
        options=Counter()
        for n in range(s+1):
            for r in range(n+1):
                options[local(n,r)]+=comb(s,n)*comb(n,r)*x**n*(1-2*x)**(s-n)
        z=Counter()
        for (u,v),p in q.items():
            for (a,b),t in options.items():
                z[u*a,min(u*b,v*a)]+=t*p
        q=z
    assert sum(q.values())==1
    return max(b for a,b in q),sum(p for (a,b),p in q.items() if a>=20),sum(p for (a,b),p in q.items() if b>=20)
def exact(sizes):
    out=[]
    for p,c,t in product([X(1,10),X(1,4),X(1,2)],[0,X(1,2)],[1,X(17,20)]):
        x=p*(1-p)*(1-c)*t*t
        best,full,robust=law(sizes,x)
        assert best==combine([(s,s//2) for s in sizes])[1]
        g=rng('leaf',sizes,p,c,t)
        n=20000;count=0
        for _ in range(n):
            state=[]
            for s in sizes:
                a=b=0
                for i in range(s):
                    r=g.random()<float(p);v=r if g.random()<float(c) else g.random()<float(p)
                    if r!=v and g.random()<float(t) and g.random()<float(t):
                        a+=1;b+=r
                state.append((a,b))
            count+=combine(state)[1]>=20
        out.append([str(p),str(c),str(t),str(full),str(robust),count,n])
    return out
def test():
    for sizes in [[3],[2,3],[4,2],[8]]:
        q=X()
        for z in product(range(3),repeat=sum(sizes)):
            groups=[];i=0
            for n in sizes:
                t=z[i:i+n];i+=n;groups.append((n-t.count(0),t.count(1)))
            a,b=combine(groups)
            count=lambda g:math.prod(comb(m,x) for m,x in g)
            assert a==count(groups) and b==min([a]+[count(groups[:j]+[(m-1,x-r)]+groups[j+1:]) for j,(m,x) in enumerate(groups) for r in [0,1] if 0<=x-r<m])
            if b>=20:q+=X(1,5)**(len(z)-z.count(0))*X(3,5)**z.count(0)
        assert law(sizes,X(1,5))[-1]==q
    assert law([7],X(1,4))[0]==15 and law([8],X(1,4))[0]==35
    print('orientation counts and exact deletions passed')
if __name__=='__main__':
    f.safe()
    if sys.argv[1:]==['test']:test()
    elif sys.argv[1:]==['count']:
        import plant_swap_support as src
        f.check('lock');f.check('pins');f.start('leaf')
        rows=src.records()
        out={}
        for n in [1,44]:
            z=field(rows,n)
            sizes=sorted(map(len,z['groups'].values()))
            z['sizes']=sizes
            z['maxima']=combine([(s,s//2) for s in sizes])
            z['law']=exact(sizes)
            print(n,sizes,z['maxima'],flush=True)
            out[str(n)]=z
        f.put('leaf',out)
    else:raise ValueError
