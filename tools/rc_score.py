"""Exact contrast with shared unknowns. No manuscript reader."""
from pathlib import Path
import sys,hashlib,math
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import accumulate
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import rc_frame as f
def rng(*k):return np.random.default_rng(int.from_bytes(hashlib.sha256(repr(('E2427',*k)).encode()).digest(),'big'))
def plan(E):
    if not E:return None
    coeff=Counter()
    l=math.lcm(*(len(t) for t in E.values()))
    for t in E.values():
        u=l//len(t)
        for i,j in t:coeff[i]+=u;coeff[j]-=u
    denom=l*len(E)
    assert sum(coeff.values())==0 and sum(max(0,v) for v in coeff.values())==denom
    return coeff,denom
def scalar(E,Y):
    if not E:return None
    c,d=plan(E)
    start=sum(v for i,v in c.items() if Y[i]==1)
    U=[v for i,v in c.items() if Y[i]==-1]
    return tuple(F(start+delta,d) for delta in (sum(min(v,0) for v in U),sum(max(v,0) for v in U),0,sum(U)))
def direct(E,Y):
    if not E:return None
    z=[F(0)]*4
    for t in E.values():
        b=[0]*4
        for i,j in t:
            x,y=Y[i],Y[j]
            b[0]+=int(x==1)-int(y!=0)
            b[1]+=int(x!=0)-int(y==1)
            b[2]+=int(x==1)-int(y==1)
            b[3]+=int(x!=0)-int(y!=0)
        for k in range(4):z[k]+=F(b[k],len(t))
    return tuple(x/len(E) for x in z)
def bounds(E,Y):
    if not E:return []
    c,d=plan(E)
    weights=[v for i,v in c.items() if Y[i]==-1]
    a=sum(v for i,v in c.items() if Y[i]==1)
    low=list(accumulate(sorted(min(v,0) for v in weights),initial=a))
    high=list(accumulate(sorted((max(v,0) for v in weights),reverse=True),initial=a))
    # Independent knapsack, each unknown can enter at most once.
    states=[(a,a)]
    for w in weights:
        states=[states[0]]+[(min(states[j][0]+w,states[j+1][0]),max(states[j][1]+w,states[j+1][1]))
                            for j in range(len(states)-1)]+[(states[-1][0]+w,states[-1][1]+w)]
    assert low==list(accumulate([x for x,y in states],min)) and high==list(accumulate([y for x,y in states],max))
    return [[str(F(x,d)),str(F(y,d))] for x,y in zip(low,high)]
def info(E,Y):
    if not E:return None
    v=scalar(E,Y)
    assert direct(E,Y)==v
    c,d=plan(E)
    tab=Counter((Y[i],Y[j]) for t in E.values() for i,j in t)
    return dict(strings=len(E),sites=len(c),pairs=sum(tab.values()),table=[[tab[x,y] for y in (1,0,-1)] for x in (1,0,-1)],
        unknown=int(sum(Y[i]==-1 for i in c)),values=list(map(str,(*v,(v[2]+v[3])/2))),
        confirmed=sum(any(Y[i]==1 and Y[j]==0 for i,j in t) for t in E.values()))
def clock(S,E):
    out={'main':E,'six':f.restrict(E,lambda i,j:S[i].mask==S[j].mask)}
    for k,func in [('sheet',lambda x:x.h),('gathering',lambda x:x.q),('middle',lambda x:x.s[3:5])]:
        for v in sorted({func(S[i]) for t in E.values() for p in t for i in p}):
            out[k+'/'+v]=f.restrict(E,lambda i,j:v not in (func(S[i]),func(S[j])))
    return out
def omits(M,Y):
    base=M['main']
    out={}
    for k,E in M.items():
        if k in ('main','six'):continue
        before={s:base[s] for s in E}
        z=info(E,Y)
        if z:
            initial=scalar(before,Y)[0]
            z['removed']=len(base)-len(E)
            z['within']=sum(len(v)!=len(base[s]) for s,v in E.items())
            z['composition_delta']=str(initial-scalar(base,Y)[0])
            z['within_delta']=str(F(z['values'][0])-initial)
        out[k]=z
    return out
def permutations(S,B,E,Y,j,n):
    # All positions of all participating strings, not just incident sites.
    # Nonparticipating strings have identically zero weight, but are shuffled too.
    c,d=plan(E)
    assert 2*d<2**62
    num=np.zeros(n,dtype=np.int64);audit=num.copy()
    change=num.copy();allmove=num.copy();fixed=0;allfixed=0
    strata=defaultdict(list)
    for s,ids in B.items():
        if len(ids)==1:
            allfixed+=1;continue
        strata[len(ids)].append(s)
    for size,keys in sorted(strata.items()):
        ix=np.array([B[s] for s in sorted(keys)])
        labels=Y[ix]
        same=(labels==labels[:,:1]).all(axis=1)
        allfixed+=int(same.sum())
        relevant=np.array([s in E for s in sorted(keys)])
        fixed+=int(same[relevant].sum())
        r=rng('shuffle',j,size)
        block=64
        for start in range(0,n,block):
            k=min(block,n-start);a=slice(start,start+k)
            z=r.permuted(np.broadcast_to(labels,(k,*labels.shape)),axis=2)
            allmove[a]+=(z!=labels).sum(axis=(1,2))
            if not any(relevant):continue
            U=z[:,relevant]
            change[a]+=(U!=labels[relevant]).sum(axis=(1,2))
            pos=ix[relevant]
            assert (np.sort(U,axis=2)==np.sort(labels[relevant],axis=1)).all()
            w=np.array([[c[int(i)] for i in t] for t in pos])
            num[a]+=((U==1)*w+((U==-1)&(w<0))*w).sum(axis=(1,2))
            # Independent pair reductions in the original pair orientation.
            loc={int(i):b for b,i in enumerate(pos.ravel())}
            edges=[(loc[i],loc[l],d//(len(E)*len(E[s]))) for s in sorted(keys) if s in E for i,l in E[s]]
            if edges:
                left,right,weight=map(np.array,zip(*edges))
                flat=U.reshape(k,-1)
                audit[a]+=((flat[:,left]==1).astype('int64')-(flat[:,right]!=0))@weight
    assert np.array_equal(num,audit)
    base=scalar(E,Y)[0]*d
    assert base.denominator==1
    return dict(wins=int((num<int(base)).sum()),ties=int((num==int(base)).sum()),scores=num.tolist(),denominator=d,
                immobile=fixed,total_immobile=allfixed,changes=change.tolist(),all_changes=allmove.tolist())
def simulate(S,B,M,j,law):
    # Canonical site order. Stable per law/seed, independent namespaces for causes, draws and masking.
    n=len(S);skeys=sorted(B);hkeys=sorted({x.h for x in S})
    it=np.array([x.y for x in S],dtype='int8')
    def coin(tag,k):return rng('draw',j,law,tag).random(k)
    if law=='transfer':Y=np.where(coin('copy',n)<.7,it,coin('fair',n)<.5)
    else:
        rates=lambda v:np.where(v<.5,.2,.8)
        a=dict(zip(skeys,rates(coin('type',len(skeys)))))
        b=dict(zip(hkeys,rates(coin('sheet',len(hkeys)))))
        u=np.array([a[x.s] for x in S]);v=np.array([b[x.h] for x in S])
        Y=coin('event',n)<{'context':u,'sheet':v,'mixed':(u+v)/2}[law]
    observed=Y.astype('int8')
    observed[coin('uncertain',n)<.10]=-1
    E=M['main']
    c=info(E,observed)
    perms=permutations(S,B,E,observed,(law,j),99)
    primary=F(c['values'][0])
    checks=dict(effect=primary>=F(1,5),other=scalar(M['six'],observed)[0]>0,confirmed=c['confirmed']>=20,reference=perms['wins']>=95)
    minimum={}
    for k,T in M.items():
        if '/' not in k: continue
        name=k.split('/')[0]
        l=scalar(T,observed)[0]
        assert l==direct(T,observed)[0]
        minimum[name]=min(minimum.get(name,1),l)
    checks.update({k:x>0 for k,x in minimum.items()})
    return dict(passed=all(checks.values()),checks=checks,minimum={k:str(x) for k,x in minimum.items()},
            before=str(scalar(E,Y.astype('int8'))[0]),main=c,wins=perms['wins'],ties=perms['ties'])
def bootstrap(S,E,Y):
    hh=sorted({S[j].h for t in E.values() for p in t for j in p})
    draws=rng('physical').multinomial(len(hh),np.ones(len(hh))/len(hh),2000)
    retained=np.zeros(2000,dtype=int)
    z=np.zeros((2000,3))
    for t in E.values():
        p=np.array([draws[:,hh.index(S[i].h)]*draws[:,hh.index(S[j].h)] for i,j in t])
        v=np.array([[int(Y[i]==1)-int(Y[j]!=0),int(Y[i]!=0)-int(Y[j]==1)] for i,j in t])
        n=p.sum(axis=0)
        retained+=n>0
        for k in range(2):z[:,k]+=v[:,k]@p/np.maximum(n,1)
    z=z[retained>0]
    z[:,:2]/=retained[retained>0,None]
    z[:,2]=z[:,:2].mean(axis=1)
    return dict(retained=retained.tolist(),undefined=int(sum(retained==0)),
                ranges=np.quantile(z,[.025,.5,.975],axis=0).tolist() if len(z) else None)
def extend(rows,S,E):
    out=Counter()
    for t in E.values():
        for i,j in t:
            a,b=S[i],S[j]
            x,y=rows[a.line]['text'],rows[b.line]['text']
            v=[]
            for u,w in [(x[:a.i-4][::-1],y[:b.i-4][::-1]),(x[a.i+4:],y[b.i+4:])]:
                n=next((j for j,(c,d) in enumerate(zip(u,w)) if c!=d),min(len(u),len(w)))
                v.extend([n,'both' if n==len(u)==len(w) else 'IT1' if n==len(u) else 'IT0' if n==len(w) else 'diff'])
            out[tuple(v)]+=1
    return [[*k,v] for k,v in sorted(out.items())]
