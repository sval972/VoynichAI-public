"""Fixed drawing-edge controls and permitted role measurements."""
import sys,hashlib,random
from collections import defaultdict,Counter
from fractions import Fraction as X
from math import fsum
from statistics import mean
from itertools import permutations
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import de_frame as f
ABC='abcdefghijklmnopqrstuvxyz'
assert f.src.s.PLAIN.pattern=='['+ABC+']+'
def rng(*key):return random.Random(int.from_bytes(hashlib.sha256(repr(('E2429',*key)).encode()).digest(),'big'))
def group(R,fn=lambda r:r['h']):
    H=defaultdict(list)
    for i,r in enumerate(R):H[fn(r)].append(i)
    return H
def avg(x):return tuple(mean(v) for v in zip(*x,strict=True))
def vector(C,i,side):return C[i]['v'][side]
def distributions(R,C,side):
    result={}
    for h,ids in group(R).items():
        p=Counter();q=Counter()
        for i in ids:
            e,*cuts=vector(C,i,side)
            p[e[0]]+=1
            for a,_ in cuts:q[a]+=X(1,len(cuts))
        result[h]=tuple(tuple(X(t[k],len(ids)) for k in ABC) for t in [p,q])
        assert all(sum(u)==1 for u in result[h])
    return result
def model(D,h,whole=False):
    K=[k for k in D if (k.split('-')[0]!=h.split('-')[0] if whole else k!=h)]
    assert K and h not in K
    P,Q=[avg([D[k][j] for k in K]) for j in range(2)]
    rating={a:(99*p+X(1,len(ABC)))/(99*(p+q)+X(2,len(ABC))) for a,p,q in zip(ABC,P,Q)}
    def performance(p,q):
        tv=sum(abs(u-v) for u,v in zip(p,q))/2
        rule=sum((u if rating[a]>X(1,2) else v if rating[a]<X(1,2) else (u+v)/2) for a,u,v in zip(ABC,p,q))/2
        delta=sum((u-v)*rating[k] for k,u,v in zip(ABC,p,q))
        assert abs(delta)<=tv and rule<=(1+tv)/2
        return list(map(float,(tv,(1+tv)/2,rule,delta)))
    evidence=dict(p=list(map(float,P)),q=list(map(float,Q)),rating={k:float(v) for k,v in rating.items()},
                  train=performance(P,Q),held=performance(*D[h]),training_sheets=len(K))
    return rating,evidence
def fits(R,C,T,side,whole=False):
    assert len(R)==len(C) and all(tuple(c['key'])==f.key(r) and len(vector(C,i,side))==r['cuts']+1 for i,(r,c) in enumerate(zip(R,C)))
    D=distributions(R,C,side)
    return {h:model(D,h,whole) for h in group(T)}
def classify(t):
    e,g,i=t
    if 20*(e-i)<1:return 'weak'
    if 3*(g-i)<=e-i:return 'interior'
    if 3*(g-i)>=2*(e-i):return 'edge'
    return 'middle'
def verdict(vals,exact):
    e,g,i=vals
    if min(abs(e-i-.05),abs(3*g-e-2*i),abs(3*g-2*e-i))<1e-9:return classify(exact())
    return classify(vals)
def rates(t):
    e,g,i=t
    return [float(v) for v in (e,g,i,e-i,g-i,g-e)]
def quick(L):
    return tuple(fsum(z)/len(L) for z in zip(*L,strict=True))
def panel(T,slot):
    if not T:return None
    H=group(T);Q=group(list(H),lambda h:h.split('-')[0])
    sheets={h:quick([slot(i,False) for i in ids]) for h,ids in H.items()}
    def at(keys):
        if not keys:return None
        t=quick([sheets[h] for h in keys])
        return [verdict(t,lambda:avg([avg([slot(i,True) for i in H[h]]) for h in keys])),rates(t)]
    main=at(list(H))
    omit={k:at([h for h in H if h!=k and h.split('-')[0]!=k]) for k in [*H,*Q]}
    return dict(main=main,sheets={h:at([h]) for h in H},omit=omit,
        stable=main[0] in ('edge','interior') and all(t and t[0]==main[0] for t in omit.values()))
def draw(T,R,rep):
    H=group(R);z=[]
    for t in T:
        gen=rng('roles',rep,*f.key(t))
        pool=H[t['h']]
        a=gen.choice(pool);k=gen.randrange(1,R[a]['cuts']-1)
        b,c=gen.sample(pool,2)
        z.append([a,k,b,c])
    return z
def probe(C,side,j,d,rule):
    a,k,b,c=d
    def values(i):return [rule[t] for t,l in vector(C,i,side)]
    if j==0:
        e,*cuts=values(a);g=cuts.pop(k)
    else:
        x,*u=values(b);y,*v=values(c)
        e,g=(y,x) if side=='end' else (x,y)
        cuts=u+v
    return e,g,mean(cuts)
def expected(C,side,M,ids):
    # One-row uniform cut and ordered pair integrated separately.
    def val(i):return [M[t] for t,l in vector(C,i,side)]
    a=[];pool=[]
    for i in ids:
        e,*u=val(i)
        g=fsum(u[1:-1])/(len(u)-2)
        a.append((e,g,(fsum(u)-g)/(len(u)-1)))
        pool.append((len(u),fsum(u)))
    interior=fsum((x+y)/(i+j) for (i,x),(j,y) in permutations(pool,2))/(len(ids)*(len(ids)-1))
    t=quick(a)
    return [rates(t),rates((t[0],t[0],interior))]
def profiles(P):
    pure=['interior','edge'];z={}
    for a in range(2):
        for b in range(2):
            out=Counter()
            for l,r in zip(P['end'][a],P['start'][b],strict=True):
                calls=[l['main'][0],r['main'][0]]
                ok=calls==[pure[a],pure[b]]
                out['correct']+=int(ok)
                out['stable_correct']+=int(ok and l['stable'] and r['stable'])
                out['wrong']+=int(pure[1-a]==calls[0] or pure[1-b]==calls[1])
                out['stable_wrong']+=int(pure[1-a]==calls[0] and l['stable'] or pure[1-b]==calls[1] and r['stable'])
            z[pure[a]+'/'+pure[b]]=out
    return z
def controls(B,C,w):
    R=B[w]['R'];T=f.targets(B,w);H=group(R)
    draws=[draw(T,R,j) for j in range(200)]
    P={};analytic={};counts={};models={};reuse=Counter();details={}
    for side in f.F:
        M=fits(R,C,T,side)
        models[side]={h:y for h,(x,y) in M.items()}
        analytic[side]={h:expected(C,side,y['rating'],H[h]) for h,(x,y) in M.items()}
        P[side]=[[],[]];counts[side]=[]
        for j,label in enumerate(('interior','edge')):
            L=P[side][j]
            buckets=defaultdict(list)
            for ds in draws:
                def score(i,exact):
                    m,e=M[T[i]['h']]
                    return probe(C,side,j,ds[i],m if exact else e['rating'])
                L.append(panel(T,score))
                for i,(a,k,b,c) in enumerate(ds):
                    h=T[i]['h'];ix=[a] if j==0 else [b,c]
                    same=sum(R[u]['p']==T[i]['p'] for u in ix)
                    cuts=sum(R[u]['cuts'] for u in ix)
                    t=score(i,False)
                    for tag in ('same_side_rows/'+str(same),'cuts/'+str(cuts),'refs/'+str(len(H[h])),
                                'letters/'+str(sum(R[u]['total'] for u in ix))):
                        buckets[tag].append(t)
            details[side+'/'+label]={k:[len(v),rates(quick(v))] for k,v in buckets.items()}
            ct=Counter(t['main'][0] for t in L)
            counts[side].append(dict(calls=ct,stable=Counter(t['main'][0] for t in L if t['stable']),
                correct=ct[label],wrong=ct['interior' if j else 'edge']))
    # Store sheet summaries, calls and all omission decisions.
    for h,ids in group(T).items():
        refs=[d[i] for d in draws for i in ids]
        reuse[h]=[len(ids),len(H[h]),len({x[0] for x in refs}),len({tuple(x[:2]) for x in refs}),
            len({tuple(x[2:]) for x in refs}),max(Counter(i for x in refs for i in [x[0],*x[2:]]).values())]
    joint=profiles(P)
    def ok(z):return z['correct']>=160 and z['wrong']<=10
    return dict(draws=draws,panels=P,models=models,analytic=analytic,counts=counts,profiles=joint,
        reuse=reuse,buckets=details,passed={k:all(map(ok,z)) for k,z in counts.items()},joint=all(map(ok,joint.values())))
def target(B,Rchars,C,w,allowed):
    T=f.targets(B,w);R=B[w]['R']
    assert all(tuple(c['key'])==f.key(t) and set(c['v'])==set(allowed) for c,t in zip(C,T,strict=True))
    common=set(map(f.key,f.targets(B,'IT')))&set(map(f.key,f.targets(B,'ZL')))
    out={}
    for side in allowed:
        z={}
        for whole in (False,True):
            M=fits(R,Rchars,T,side,whole)
            def slot(i,exact):
                v=T[i];m,e=M[v['h']];rule=m if exact else e['rating']
                a,*u=[rule[t] for t,n in vector(C,i,side)]
                assert len(u)==v['cuts']
                g=u.pop(v['rank'])
                return a,g,mean(u)
            ob=panel(T,slot)
            if whole:
                z['whole_gathering']=ob
                z['whole_models']={h:y for h,(x,y) in M.items()}
                continue
            z['primary']=ob
            z['row_weighted']=rates(quick([slot(i,False) for i in range(len(T))]))
            H=group(T)
            z['conditions']={}
            for k,fn in [('common',lambda r:f.key(r) in common),('certain',lambda r:not r['uncertain']),
                         ('herbal',lambda r:r['zone'][0]=='P0' and r['zone'][2]=='H'),('local',lambda r:r['local']),
                         ('train',lambda r:r['label']=='train'),('validation',lambda r:r['label']=='validation')]:
                ids=[i for i,r in enumerate(T) if fn(r)]
                if not ids:z['conditions'][k]=None;continue
                A=[T[i] for i in ids];v=panel(A,lambda i,b:slot(ids[i],b))
                z['conditions'][k]=[len(A),len(group(A)),v['main']]
            v=[t[1] for t in ob['sheets'].values()]
            r=rng('boot',w)
            draws=[quick(r.choices(v,k=len(v))) for _ in range(2000)]
            z['bootstrap']=[[sorted(x)[j] for j in (49,999,1949)] for x in zip(*draws)]
            detail={}
            for i,t in enumerate(T):
                edge,*cuts=vector(C,i,side);gap=cuts.pop(t['rank'])
                for j,positions in enumerate([[edge],[gap],cuts]):
                    for a,l in positions:
                        wt=1/(len(H)*len(H[t['h']])*len(positions))
                        for k in ['length/'+str(min(6,l)),'sign/'+a]:
                            entry=detail.setdefault(k,[[0,0,0] for _ in range(3)])[j]
                            entry[0]+=1;entry[1]+=wt;entry[2]+=wt*M[t['h']][1]['rating'][a]
            z['parts']=detail
        out[side]=z
    return out
