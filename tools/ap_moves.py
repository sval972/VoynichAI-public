"""B–D. Fixed saved starting ratings, marker changes and idealized sampling."""
import sys,math,itertools
from collections import defaultdict
from fractions import Fraction as F
from statistics import mean
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ap_frame as f
def subsets(H):
    yield 'all',H
    for a in sorted(set(H)|set(map(f.q,H))):
        yield a,{h:t for h,t in H.items() if a!=h and f.q(h)!=a}
def group(R,ids):
    H=defaultdict(list)
    for j in ids:H[R[j]['h']].append(j)
    return H
def data(R,w):
    M=f.ratings(w)
    assert set(M)=={r['h'] for r in R}
    return [[F(M[r['h']][a]) for a in r['A']] for r in R]
def row(r,a,mode='all',g=None):
    if g is None:g=f.gi(r)
    j=f.like(r) if mode=='match' else [x for x in range(1,r['cuts']+(mode=='all')) if x!=g]
    return a[0],a[g],mean(a[x] for x in j)
def means(R,A,H,mode='all',change=None):
    T=[]
    for L in H.values():
        t=[row(R[i],A[i],mode,(change or {}).get(i)) for i in L]
        T.append(list(map(mean,zip(*t))))
    return list(map(mean,zip(*T)))
def decompose(R,A,shared):
    H=group(R,range(len(R)));L=group(R,[j for j,r in enumerate(R) if f.like(r)])
    def rec(M,mode='all'):
        e,g,i=means(R,A,M,mode)
        return [sum(map(len,M.values())),len(M),*map(float,[e,g,i,g-i])]
    x=dict(original=rec(H),sheets=rec({h:H[h] for h in L}),rows=rec(L),nonfinal=rec(L,'trim'),matched=rec(L,'match'))
    for k,p in [('certain',lambda r:not r['uncertain']),('common',lambda r:f.key(r) in shared)]:
        x[k]=rec(group(R,[j for t in L.values() for j in t if p(R[j])]),'match')
    x['oms']={a:rec(T,'match') for a,T in subsets(L)}
    x['comparators']=sum(len(f.like(r)) for r in R)
    return x
def sample(n,k):
    if k is None:return None
    for j in range(n+1):
        if 20*math.comb(n-k,j)<=math.comb(n,j):
            return [j,float(F(math.comb(n-k,j),math.comb(n,j)))]
def worst(v,m):
    order=sorted((k for k in v if v[k]>0),key=lambda k:(-v[k],k))
    remain=m;err=None;safe=None;tail=sum(v[k] for k in order)
    for n in range(len(order)+1):
        if remain<0 and err is None:err=n
        if tail<=m and safe is None:safe=n
        if n<len(order):
            remain-=v[order[n]];tail-=v[order[n]]
    assert safe is not None
    return dict(n=len(v),k=err,sample=sample(len(v),err),protect=safe,order=order,possible=str(m-remain))
def options(r,wide):
    return [k for k in range(2,r['cuts']) if k!=f.gi(r) and (wide or abs(k-f.gi(r))==1)]
def margins(t):
    e,g,i=t
    return {'band':3*g-2*e-i,'sep':e-i-F(1,20)}
def calc(R,A,wide):
    H=group(R,range(len(R)))
    moves={}
    for i,r in enumerate(R):
        X=options(r,wide)
        if X:moves[i]=min(X,key=lambda j:(A[i][j],j))
    U={}
    for name,M in subsets(H):
        T=means(R,A,M)
        U[name]={}
        for k,m in margins(T).items():
            assert m>=0
            rows={};sheets=defaultdict(F)
            for h,L in M.items():
                for i in L:
                    if i not in moves:continue
                    r=R[i];d=max(F(0),A[i][f.gi(r)]-A[i][moves[i]])
                    rows[i]=d*(F(1,r['cuts']-1)+3*(k=='band'))/(len(L)*len(M))
                    sheets[h]+=rows[i]
            z=dict(margin=str(m),rows=worst(rows,m),sheets=worst(sheets,m))
            for unit in ('rows','sheets'):
                u=z[unit]
                if u['k'] is not None:
                    ids=u['order'][:u['k']]
                    pick={i:moves[i] for i in rows if rows[i]>0 and (i if unit=='rows' else R[i]['h']) in ids}
                    t=means(R,A,M,change=pick)
                    assert margins(t)[k]==m-sum(rows[i] for i in pick)<0
                    u.update(attain=sorted(pick.items()),changed=list(map(str,t)))
            U[name][k]=z
    J={}
    for unit in ('rows','sheets'):
        n=U['all']['band'][unit]['n']
        K=[s[unit]['k'] for t in U.values() for s in t.values()]
        best=min((i for i in K if i is not None),default=None)
        J[unit]=dict(n=n,k=best,impossible=K.count(None),total=len(K),sample=sample(n,best))
    return dict(frames=U,overall=J)
def test():
    for n in range(1,10):
        for k in range(1,n+1):
            m=next(j for j in range(n+1) if 20*sum(all(x>=k for x in t) for t in itertools.combinations(range(n),j))<=math.comb(n,j))
            assert sample(n,k)[0]==m
    for a,m,b in [(3,F(1,5),2),(0,F(1,40),3)]:
        z={i:F(d,300)*(a+F(1,o)) for i,(o,d) in enumerate([(3,12),(2,6),(4,8)])}
        assert worst(z,m)['k']==b
    assert worst({0:1,1:1},1)['k']==2 and worst({0:1},1)['k'] is None
    R=[dict(h='q%d-a'%(i//2),cuts=5,rank=1) for i in range(6)]
    A=[[F(x,10) for x in [8,1,9,4,2,1]] for _ in R]
    for wide in [True,False]:
        s=calc(R,A,wide)['frames']['all']['band']
        H=group(R,range(6))
        k=min((len(u) for a in itertools.product([2]+options(R[0],wide),repeat=6)
               for u in [{i:x for i,x in enumerate(a) if x!=2}] if margins(means(R,A,H,change=u))['band']<0),default=None)
        assert s['rows']['k']==k
if __name__=='__main__':
    f.safe();test()
    if sys.argv[1:]==['produce']:
        f.check('lock');f.check('extras');assert f.get('verified_native')['ok']
        B=f.read(False)
        shared=set.intersection(*({f.key(r) for r in R if f.like(r)} for R in B.values()))
        assert len(shared)==51
        X={}
        for w,R in B.items():
            A=data(R,w)
            X[w]=dict(scalar=decompose(R,A,shared),adjacent=calc(R,A,False),wide=calc(R,A,True))
        f.put('moves',X)
    else:assert sys.argv[1:]==['test']
