"""Marker-only position diagnostic and interval certificates."""
import sys,math
from pathlib import Path
from collections import defaultdict,Counter
from itertools import groupby,combinations,permutations,product
from statistics import mean
from fractions import Fraction as X
sys.path.insert(0,str(Path(__file__).resolve().parent))
from de_score import rng,f
def connection(a,b):
    if a['p']!=b['p'] or a['n']+1!=b['n'] or a['serial']+1!=b['serial']:return 'gap'
    if b['loc'] not in ('+','*'):return 'placement'
    if a['zone']!=b['zone']:return 'zone'
    if a['end']!=b['opening']:return 'orphan'
    return 'break' if a['end'] else 'inside'
def links(G):
    return {f.key(a):connection(a,b) for a,b in zip(G,G[1:]) if a['p']==b['p']}
def build(G,keys,ok):
    out=[]
    for r in G:
        if f.key(r) not in keys:continue
        if not out or f.key(out[-1][-1]) not in ok or connection(out[-1][-1],r) not in ('inside','break'):out.append([])
        out[-1].append(r)
    return out
def pack(A):
    full=[t for t in A if len(t)>=3]
    sizes=Counter(map(len,A))
    return dict(rows=sum(map(len,A)),sizes=sizes,all_edges=sum(len(t)-1 for t in A),
                all_disjoint=sum(len(t)//2 for t in A),qualified_edges=sum(len(t)-1 for t in full),
                disjoint=sum(len(t)//2 for t in full),quads=sum(len(t)-3 for t in full),
                packs=sum(len(t)//4 for t in full),sheets=len({t[0]['h'] for t in full}),
                breaks=sum(r['end'] for t in full for r in t[:-1]))
def coef(n,i,j):
    return -X(1,n-1) if j==i+1 else X(2,(n-1)*(n-2))
def delta(x):
    return sum(coef(len(x),i,j)*abs(x[i]-x[j]) for i,j in combinations(range(len(x)),2))
def four(a,b,c,d):return abs(a-c)+abs(b-d)-abs(a-d)-abs(b-c)
def weights(A):
    p=Counter(t[0]['p'] for t in A)
    h=Counter(x for x,y in {(t[0]['h'],t[0]['p']) for t in A})
    return [X(1,len(h)*h[t[0]['h']]*p[t[0]['p']]) for t in A]
def levels(A,values):
    M=defaultdict(lambda:defaultdict(list))
    for t,v in zip(A,values,strict=True):M[t[0]['h']][t[0]['p']].append(v)
    return {h:mean(mean(u) for u in L.values()) for h,L in M.items()}
def contrast(A,name,seg=False):
    W=weights(A);scores=[];quad=[];Q=[];hist=Counter();parts=[]
    for t,w in zip(A,W):
        x=[X(v['rank']+1,v['cuts']+1) if seg else X(v['left'],v['total']) for v in t]
        d=delta(x);scores.append(d)
        assert d==mean(abs(a-b) for i,a in enumerate(x) for b in x[i+2:])-mean(abs(a-b) for a,b in zip(x,x[1:]))
        q=[four(*x[j:j+4]) for j in range(len(x)-3)]
        if q:
            Q.append(t);quad.append(mean(q));hist.update((a>0)-(a<0) for a in q)
        n=len(x)
        parts.append((n,[[abs(v-u)*w*(coef(n,0,1)-coef(n,0,2)) for v in x] for u in x],
                      sum(abs(a-b) for a,b in combinations(x,2))*w*coef(n,0,2)))
    den=math.lcm(*(v.denominator for n,g,c in parts for L in g for v in [c,*L]))
    V=[(n,[[int(v*den) for v in L] for L in g],int(c*den)) for n,g,c in parts]
    observed=sum(w*v for w,v in zip(W,scores));S=levels(A,scores)
    assert observed==mean(S.values())
    gen=rng('position',name)
    null=[]
    for j in range(1000):
        y=0
        for n,g,c in V:
            order=list(range(n))
            if j:gen.shuffle(order)
            y+=c+sum(g[a][b] for a,b in zip(order,order[1:]))
        if j:null.append(y)
        else:assert y==observed*den
    return dict(value=str(observed),inclusive=1+sum(z>=observed*den for z in null),ties=sum(z==observed*den for z in null),
                sheet={k:str(v) for k,v in S.items()},omit={k:str(mean(v for h,v in S.items() if h!=k)) if len(S)>1 else None for k in S},
                quads=str(mean(levels(Q,quad).values())) if Q else None,signs=hist,runs=list(map(str,scores)))
def interval(r,b):
    L=r['left'];R=r['total']-L
    return X(L,L+b*R),X(b*L,b*L+R)
def bound(box):
    n=len(box)
    low=high=0
    for i,j in combinations(range(n),2):
        (a,b),(c,d)=box[i],box[j]
        k=coef(n,i,j)
        u=k*max(0,a-d,c-b);v=k*max(b-c,d-a)
        low+=min(u,v);high+=max(u,v)
    vals=sorted(set(sum(box,())))
    if all(a==b for a,b in box):
        x=tuple(a for a,b in box)
        return [low,high],[(delta(x),x)]*2,True
    if n>13:
        mid=[(a+b)/2 for a,b in box]
        wit=[]
        for fn in (min,max):
            x=mid[:]
            for _ in range(2):
                for i,(a,b) in enumerate(box):
                    x[i]=fn([a,b,*[v for v in x if a<=v<=b]],key=lambda v:delta(x[:i]+[v]+x[i+1:]))
            wit.append((delta(x),x))
        return [low,high],wit,False
    # Nested sets of rows still above each endpoint. Integrate signed cut costs over adjacent levels.
    size=1<<n;allbits=size-1
    cut=[]
    for m in range(size):
        near=((m^(m>>1))&((1<<(n-1))-1)).bit_count()
        far=m.bit_count()*(n-m.bit_count())-near
        cut.append(2*far-(n-2)*near)
    scale=math.lcm(*(v.denominator for v in vals));den=scale*(n-2)*(n-1)
    wit=[]
    for fn in (min,max):
        z=[None]*size;z[-1]=(0,())
        for a,b in zip(vals,vals[1:]):
            for j in range(n):
                bit=1<<j
                for i in range(size):
                    if i&bit or z[i|bit] is None:continue
                    z[i]=z[i|bit] if z[i] is None else fn(z[i],z[i|bit])
            must=sum(1<<j for j,(l,h) in enumerate(box) if l>=b)
            can=sum(1<<j for j,(l,h) in enumerate(box) if h>=b)
            span=int((b-a)*scale)
            z=[(v[0]+span*cut[i],v[1]+(i,)) if v and (i&must)==must and (i|can)==can else None for i,v in enumerate(z)]
        value,path=fn(v for v in z if v is not None)
        x=tuple(vals[sum(bool(m&(1<<j)) for m in path)] for j in range(n))
        assert all(a<=u<=b for u,(a,b) in zip(x,box)) and low<=delta(x)==X(value,den)<=high
        wit.append((delta(x),x))
    return [low,high],wit,True
def widths(A,b):
    V=[];W=weights(A);values=[0]*6
    for t,w in zip(A,W):
        box=[interval(r,b) for r in t]
        rel,z,ok=bound(box)
        pair=[v for v,x in z]
        limits=pair if ok else rel
        for i,x in enumerate([*rel,*limits,*pair]):values[i]+=w*x
        V.append(dict(exact=ok,range=list(map(str,limits)),witness=[[str(a),list(map(str,x))] for a,x in z]))
    return dict(values=list(map(str,values)),runs=V)
def run(B):
    G={w:B[w]['G'] for w in f.W}
    E={w:links(G[w]) for w in f.W}
    K={w:set(map(f.key,G[w])) for w in f.W}
    out={w:dict(links=Counter(E[w].values())) for w in f.W}
    for label in ('full','inside','shared'):
        allowed={'inside'} if label=='inside' else {'inside','break'}
        ok={w:{k for k,v in E[w].items() if v in allowed} for w in f.W}
        A={}
        for w in f.W:
            runs=build(G[w],K[w] if label!='shared' else set.intersection(*K.values()),
                       ok[w] if label!='shared' else set.intersection(*ok.values()))
            out[w][label]=pack(runs)
            A[w]=[t for t in runs if len(t)>=3]
        if all(out[w][label]['qualified_edges']>=30 and out[w][label]['sheets']>=10 for w in f.W):
            for w in f.W:
                t=out[w][label]
                t['letters']=contrast(A[w],label);t['segments']=contrast(A[w],label,True)
                if label=='full':
                    t['widths']={str(b):widths(A[w],b) for b in (X(1),X(3,2),X(2))}
                    assert t['widths']['1']['values'][2]==t['letters']['value']
    return out
def test():
    assert Counter(four(*a) for a in permutations(range(4)))=={-2:8,0:8,2:8}
    assert all(four(*x)==0 for x in product(range(5),repeat=4) if tuple(sorted(x))==x)
    assert four(0,1,3,2)==0 and four(0,2,0,2)==-4
    adj=[sum(abs(a-b) for a,b in zip(v,v[1:])) for v in permutations(range(4))]
    assert sum(x<=3 for x in adj)==2 and X(sum(adj),24*3*8)==X(5,24)
    for b in (X(1),X(3,2),X(2)):
        for seq in product([1,2,3],repeat=4):
            box=[interval(dict(left=i,total=4),b) for i in seq]
            _,v,exact=bound(box)
            u=set(sum(box,()))
            a=[delta(t) for t in product(*[[x for x in u if l<=x<=h] for l,h in box])]
            assert exact and v[0][0]==min(a) and v[1][0]==max(a)
    print('ordered ties, monotone sequences, all 24 orders and endpoint extrema passed')
if __name__=='__main__':
    f.safe()
    if sys.argv[1:]==['test']:test()
    elif sys.argv[1:]==['run']:
        f.check('pins');f.check('lock');f.start('geometry')
        z=run(f.get('mask'));f.put('geometry',z)
        print([(w,k,z[w][k]['qualified_edges'],z[w][k]['sheets']) for w in f.W for k in ['full','inside','shared']])
    else:raise ValueError
