"""Literal availability, independent of the repository reader."""
from collections import Counter,defaultdict
from itertools import accumulate,product
from statistics import mean
from fractions import Fraction as F
import math,random,hashlib
from ue_frame import q,absent,choices
def rng(*k):
    return random.Random(int.from_bytes(hashlib.sha256(repr(('E2428',*k)).encode()).digest(),'big'))
def slots(r,mode='main'):
    if mode=='main':return r['ids']
    d=r['d'];n=r['n'];a=r['a']
    assert mode in ('both','length')
    return [j for j in range(1,len(n)-1) if d[-1] and d[j] and d[j-1] and n[j]==n[-1] and
            (mode=='length' or (a[j][0],a[j][-1])==(a[-1][0],a[-1][-1]))]
def spans(r):
    d=[0,*accumulate(r['n'])]
    return [(d[i],d[i+1]) for i in [len(r['n'])-1,*r['ids']]]
def suffix(t):
    return [j for j in range(5,len(t)-5) if t[j]==t[-1]]
def queries(rows,mode='main'):
    T={}
    for i,r in enumerate(rows):
        if mode=='suffix':
            t=''.join(r['a']);ids=suffix(t)
            if ids:T[i]=[t[-5:]]+[t[j-4:j+1] for j in ids]
        else:
            ids=slots(r,mode)
            if ids:T[i]=[r['a'][-1]]+[r['a'][j] for j in ids]
    return T
def occurrence(rows,terms):
    # All overlapping hits. D, P, outer-aligned, edge category.
    byfirst=defaultdict(set)
    for t in terms:byfirst[t[0]].add(len(t))
    z={t:[] for t in terms}
    for k,r in enumerate(rows):
        line=''.join(r['a']);n=len(line)
        end=[0,*accumulate(r['n'])]
        possible=set(end)
        sure={0,n}|{i for i,b in zip(end[1:-1],r['d'],strict=True) if b}
        for i,c in enumerate(line):
            for width in byfirst.get(c,()):
                j=i+width
                if j>n:continue
                t=line[i:j]
                if t not in z:continue
                outer=i in possible and j in possible
                d=i in sure and j in sure and possible.isdisjoint(range(i+1,j))
                p=outer and sure.isdisjoint(range(i+1,j))
                assert not d or p
                edge=('whole' if j==n else 'start') if i==0 else ('end' if j==n else 'internal')
                z[t].append((k,d,p,outer,edge))
    return z
def grade(rows,T,donors=None):
    if donors is None:donors=rows
    hit=occurrence(donors,{t for v in T.values() for t in v})
    data={};cache={}
    for i,v in T.items():
        h=rows[i]['h'];data[i]=[]
        for t in v:
            if (t,h) not in cache:
                L=[e for e in hit[t] if donors[e[0]]['h']!=h]
                d,p,o=(sum(z[j] for z in L) for j in [1,2,3])
                s=len(L)
                assert 0<=d<=p<=o<=s
                cat='absent' if not s else 'D' if d else 'optional' if p else 'internal_cut' if o else 'inside_token'
                labels=Counter(e[-1] for e in L)
                loc='absent' if not L else next(iter(labels)) if len(labels)==1 else 'mixed'
                cache[t,h]=dict(hits=[d,p,o,s],kind=cat,where=loc,locations=labels)
            data[i].append(cache[t,h])
    return data
def group(rows,T):
    m=defaultdict(list)
    for i in T:m[rows[i]['h']].append(i)
    return m
def weights(rows,T):
    m=group(rows,T)
    return {i:F(1,len(m)*len(L)) for L in m.values() for i in L}
def rowmeans(L):
    def v(x):
        d,p,o,s=x['hits']
        return [int(z) for z in (not d,not p,not s,p>0 and not d,o>0 and not p,s>0 and not o)]
    z=list(zip(*map(v,L)))
    return [(F(t[0]),F(sum(t[1:]),len(t)-1)) for t in z]
def stats(rows,data,ids=None):
    if ids is None:ids=list(data)
    if not ids:return None
    W=weights(rows,ids)
    out=[[F(),F()] for _ in range(6)]
    for i,w in W.items():
        for pair,(a,b) in zip(out,rowmeans(data[i]),strict=True):pair[0]+=a*w;pair[1]+=b*w
    assert all(v==sum(t[k] for t in out[2:]) for k,v in enumerate(out[0]))
    return dict(rows=len(ids),controls=sum(len(data[i])-1 for i in ids),sheets=len(group(rows,ids)),
                gatherings=len({q(rows[i]) for i in ids}),strict=sum(all(rows[i]['d']) for i in ids),
                rates={k:[str(a),str(b),str(a-b)] for k,(a,b) in zip(('D','P','S','optional','internal_cut','inside_token'),out)})
def contrast(rows,T,flag):
    L={}
    for i,v in T.items():
        a,*b=[int(flag(t,rows[i]['h'])) for t in v]
        L[i]=F(a)-F(sum(b),len(b))
    return L
def summaries(rows,L):
    m=group(rows,L)
    if not m:return None
    V={h:mean(L[i] for i in ids) for h,ids in m.items()}
    return [len(L),len(m),str(mean(V.values()))]
def omissions(rows,L):
    out={}
    for name,key in [('sheet',lambda r:r['h']),('gathering',q),('character',lambda r:r['last'][-1])]:
        out[name]={k:summaries(rows,{i:v for i,v in L.items() if key(rows[i])!=k})
                   for k in sorted({key(rows[i]) for i in L})}
    return out
def resample(rows,L,w):
    V=[mean(L[i] for i in ids) for ids in group(rows,L).values()]
    gen=rng('resample',w)
    z=sorted(sum(gen.choices(list(map(float,V)),k=len(V)))/len(V) for _ in range(2000))
    return [z[49],(z[999]+z[1000])/2,z[1949]]
def index(rows,terms,synthetic=False):
    z={t:set() for t in terms}
    lens=sorted(set(map(len,terms)))
    for r in rows:
        h=r['h'];s=''.join(r['a'])
        if synthetic:
            # The only multi-letter starts in the query alphabet are token initials.
            # Widths and final symbols force an exact token. Singletons recur anywhere.
            if 1 in lens:
                for c in s:
                    if c in z:z[c].add(h)
            for t in r['a']:
                if t in z:z[t].add(h)
            continue
        for n in lens:
            for i in range(len(s)-n+1):
                t=s[i:i+n]
                if t in z:z[t].add(h)
    return z
def disrupt(rows,i,v,tag,j):
    r=rows[i]
    keys=[len(r['n'])-1,*r['ids']]
    assert v==[r['a'][a] for a in keys]
    b=v.copy()
    rng('permutation',tag,j,r['p'],r['i']).shuffle(b)
    a=r['a'].copy()
    for x,t in zip(keys,b):a[x]=t
    return b,r|dict(a=a)
def evaluation(rows,tag,N,synthetic=False,audit=False):
    T=queries(rows)
    assert T
    W=weights(rows,T)
    terms={t for v in T.values() for t in v}
    look=index(rows,terms,synthetic)
    if synthetic:
        assert look==index(rows,terms)
        assert all(len(t)==1 or len(look[t])>=1 for t in terms)
    L=contrast(rows,T,lambda t,h:absent(look[t],h))
    base=sum(W[i]*v for i,v in L.items())
    drop=omissions(rows,L)
    less=[r for r in rows if q(r)!='q20']
    J=queries(less)
    Z=index(less,terms,synthetic)
    rebuilt=summaries(less,contrast(less,J,lambda t,h:absent(Z[t],h)))
    checks=dict(effect=base>=F(3,100),without20=bool(rebuilt) and F(rebuilt[2])>0)
    for k,b in drop.items():checks[k]=bool(b) and all(v and F(v[2])>0 for v in b.values())
    d=math.lcm(*( (W[i]/(len(v)-1)).denominator for i,v in T.items()))
    weights0={i:int(W[i]*d/(len(v)-1)) for i,v in T.items()}
    def num(A,U):
        return sum(weights0[i]*((len(v)-1)*int(absent(A[v[0]],rows[i]['h']))-
            sum(absent(A[t],rows[i]['h']) for t in v[1:])) for i,v in U.items())
    assert base*d==num(look,T)
    scores=[];fixed=[];moves=[]
    for j in range(N):
        R=rows.copy();U={};affected=slots0=0
        for i,v in T.items():
            U[i],R[i]=disrupt(rows,i,v,tag,j)
            affected+=v!=U[i]
            slots0+=sum(a!=b for a,b in zip(v,U[i]))
        alt=index(R,terms,synthetic)
        if synthetic:assert alt==look
        if audit and j==0:assert alt==index(R,terms)
        scores.append(num(alt,U));fixed.append(num(look,U))
        moves.append([affected,slots0])
    z=int(base*d)
    wins=sum(x<z for x in scores)
    checks['wins']=wins>={39:38,199:190}.get(N,N)
    return dict(base=str(base),den=d,drop=drop,without20=rebuilt,checks=checks,passed=all(checks.values()),
                wins=wins,ties=scores.count(z),fixedwins=sum(x<z for x in fixed),fixedties=fixed.count(z),
                scores=scores,fixed=fixed,moves=moves)
