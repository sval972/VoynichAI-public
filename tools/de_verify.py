"""Receipt-only checks for adjacency, interval, visual and control summaries."""
from pathlib import Path
import sys,hashlib,random,math
from fractions import Fraction as F
from collections import Counter,defaultdict
from statistics import mean
from itertools import product,combinations
sys.path.insert(0,str(Path(__file__).resolve().parent))
import de_frame as f
def limits(box):
    # Add coordinates one by one in weakly increasing order.
    n=len(box);grid=sorted({x for t in box for x in t})
    mul=math.lcm(*(x.denominator for x in grid))
    dp={0:(0,0)}
    for x in grid:
        v=int(x*mul)
        for m in range(1<<n):
            if m not in dp:continue
            a,b=dp[m]
            for i,(l,h) in enumerate(box):
                k=m|1<<i
                if k==m or x<l or x>h:continue
                # n times negative adjacency plus twice all pairs.
                inc=v*sum((2-n*(abs(j-i)==1))*(1 if m>>j&1 else -1) for j in range(n) if i!=j)
                y,z=dp.get(k,(a+inc,b+inc))
                dp[k]=(min(y,a+inc),max(z,b+inc))
    return [F(t,mul*(n-2)*(n-1)) for t in dp[(1<<n)-1]]
def geo():
    B=f.get('mask');geo=f.get('geometry')
    seq={};edges={}
    for w in f.W:
        seq[w]={f.key(r):r for r in B[w]['G']}
        edges[w]=set()
        for k,r in seq[w].items():
            p,n,z=k
            l=(p,n+1,z)
            if l not in seq[w]:continue
            s=seq[w][l]
            if r['serial']+1==s['serial'] and r['zone']==s['zone'] and s['loc'] in ('+','*') and r['end']==s['opening']:edges[w].add(k)
    for w in f.W:
        for name in ['full','inside','shared']:
            z=geo[w][name];R=seq[w]
            e=edges[w] if name=='full' else {k for k in edges[w] if not R[k]['end']} if name=='inside' else set.intersection(*edges.values())
            nodes=R.keys() if name!='shared' else set.intersection(*(set(v) for v in seq.values()))
            A=[]
            for k in sorted(nodes):
                p,n,kind=k
                if (p,n-1,kind) in e:continue
                run=[R[k]]
                while k in e:
                    n+=1;k=(p,n,kind);run.append(R[k])
                if len(run)>=3:A.append(run)
            assert len(e)==z['all_edges'] and sum(len(t)-1 for t in A)==z['qualified_edges']
            assert sum(len(t)//4 for t in A)==z['packs'] and sum(len(t)-3 for t in A)==z['quads']
            if 'letters' not in z:continue
            sides=Counter(a[0]['p'] for a in A)
            sheets=Counter(h for h,p in set((a[0]['h'],a[0]['p']) for a in A))
            wt=[F(1,len(sheets)*sheets[a[0]['h']]*sides[a[0]['p']]) for a in A]
            assert sum(wt)==1
            for field in ['letters','segments']:
                tag=z[field]
                tables=[]
                for a,r in zip(A,wt):
                    n=len(a);x=[F(t['left'],t['total']) if field=='letters' else F(t['rank']+1,t['cuts']+1) for t in a]
                    tables.append([[r*abs(u-v)/((n-1)*(n-2)) for u in x] for v in x])
                den=math.lcm(*(x.denominator for t in tables for row in t for x in row))
                G=[[[int(v*den) for v in row] for row in t] for t in tables]
                base=sum(sum(row) for t in G for row in t)
                rng=random.Random(int(hashlib.sha256(repr(('E2429','position',name)).encode()).hexdigest(),16))
                ref=[]
                for rep in range(1000):
                    num=base
                    for t in G:
                        ids=list(range(len(t)))
                        if rep:rng.shuffle(ids)
                        num-=len(t)*sum(t[i][j] for i,j in zip(ids,ids[1:]))
                    ref.append(num)
                assert ref[0]==F(tag['value'])*den and tag['inclusive']==sum(k>=ref[0] for k in ref) and tag['ties']==ref.count(ref[0])-1
                assert all(F(v)==mean(F(x) for k,x in tag['sheet'].items() if k!=h) for h,v in tag['omit'].items())
            for key,col in z.get('widths',{}).items():
                b=F(key);endpoints=[F(0),F(0)]
                for wgt,a,r in zip(wt,A,col['runs'],strict=True):
                    box=[]
                    for t in a:
                        l=t['left'];h=t['total']-l
                        box.append((1/(1+b*h/l),1/(1+h/(b*l))))
                    if r['exact']:assert limits(box)==list(map(F,r['range']))
                    for j,(v,y) in enumerate(r['witness']):
                        x=list(map(F,y))
                        assert all(l<=p<=h for p,(l,h) in zip(x,box))
                        assert F(v)==mean(abs(p-q) for i,p in enumerate(x) for q in x[i+2:])-mean(abs(p-q) for p,q in zip(x,x[1:]))
                        endpoints[j]+=wgt*F(v)
                assert endpoints==list(map(F,col['values'][-2:]))
        print(w,'position runs, ranks, bounds and witnesses passed',flush=True)
def visual():
    for t in f.get('leaf').values():
        cases=[]
        for n in t['sizes']:
            opts=[]
            for a in range(n+1):
                for b in range(n-a+1):
                    k=math.comb(a+b,a)
                    ways=math.comb(n,a)*math.comb(n-a,b)
                    opts.append((a+b,k,ways,math.comb(a+b-1,a-1) if a else k))
                    if b:opts[-1]=(*opts[-1][:3],min(opts[-1][3],math.comb(a+b-1,a)))
            cases.append(opts)
        counts=Counter();top=[0,0]
        for state in product(*cases):
            m=math.prod(t[1] for t in state)
            worst=min(m//u[1]*u[3] for u in state)
            k=sum(u[0] for u in state)
            for j,number in enumerate((m,worst)):
                top[j]=max(top[j],number)
                if number>=20:counts[j,k]+=math.prod(u[2] for u in state)
        assert t['maxima']==top
        for p,c,r,full,robust,y,n in t['law']:
            x=F(p)*(1-F(p))*(1-F(c))*F(r)**2
            for j,v in enumerate([full,robust]):
                assert F(v)==sum(counts[j,k]*x**k*(1-2*x)**(t['sheets']-k) for k in range(t['sheets']+1))
    print('visual resolution and probabilities passed')
if __name__=='__main__':
    f.safe();f.check('lock');f.check('pins')
    geo();visual()
