import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from opens_mask import *
import numpy as np
from opens_live import admitted
from functools import lru_cache
from opens_F import seed
ABC=''.join(x for x in old.ABC if x not in 'pfkt')
tags=['flat','favorite','opposed','plant']
@lru_cache(None)
def stock(l,b):
    return tuple(u[:b]+'*'+u[b:] for u in (''.join(v) for v in itertools.islice(itertools.product(ABC,repeat=l-1),16)))
def makeX(G,t,k,p=.90,scope='G'):
    out=[]
    for a in G['T']:
        z=stock(*a['shape']);m=len(z)
        def draw(tag,n,u):return (seed(scope,k,tag,u)*n)>>256
        j=draw('choice',m,a['key'])
        if t=='favorite' and draw('use',2,a['key']):j=draw('fav',m,a['o']+a['shape'])
        if m>1 and t in ('opposed','plant'):
            u=a['line']^(t=='opposed' and draw('orientation',2,[a['q'],*a['shape']]))
            j=draw('choice',m//2,a['key'])+(m//2)*(u^(draw('prefer',100,a['key'])>=round(100*p)))
        out.append(z[j])
    return out
def weights(T,E):
    a=Counter(tuple(T[i]['o']) for i,j in E)
    b=Counter({tuple(T[i]['o']):T[i]['h'] for i,j in E}.values())
    d=[len(b)*a[tuple(T[i]['o'])]*b[T[i]['h']] for i,j in E]
    n=math.lcm(*d);assert 2*n<2**62
    w=np.array([n//x for x in d],dtype=np.int64)
    assert sum(map(int,w))==n
    return w,n
def encode(K):
    d={};return np.array([d.setdefault(x,len(d)) for x in K])
def held(K,Y):
    # columns = sites, rows = original then disruption replicates
    n=np.bincount(K)
    order=K.argsort()
    a=np.add.reduceat(Y[:,order],np.cumsum(n)-n,axis=1,dtype=np.int32)
    return a[:,K],n[K]
def forecast(T,X,Y):
    q0=[a['q'] for a in T]
    def fit(A,prior):
        a,b=held(encode(A),Y);c,d=held(encode(zip(q0,A)),Y)
        v=a-c;w=b-d
        return np.log((w-v+prior)/(v+prior)),w
    f,n=fit(X,.5);s,_=fit([tuple(a['shape']) for a in T],1)
    return f-s,n
def coins(T,key):
    O=sorted({tuple(t['o']) for t in T})
    b={x:np.random.default_rng(seed('Gswap',key,x)).integers(2,size=199,dtype=np.int8) for x in O}
    return np.array([np.r_[np.int8(0),b[tuple(t['o'])]] for t in T],dtype=np.int8).T
def score(G,X,key,real=False):
    T=G['T'];E=G['E']
    assert len(T)==len(X)
    for t,f in zip(T,X):
        assert t['shape']==[len(f),f.index('*')] and f.count('*')==1 and set(f)<=set(ABC+'*')
    line=np.array([a['line'] for a in T],dtype=np.int8)
    i,j=np.array(E).T
    assert not line[i].any() and line[j].all()
    w,n=weights(T,E)
    Y=coins(T,key)^line
    S,N=forecast(T,X,Y)
    delta=(S[:,i]-S[:,j])*(1-2*Y[:,i])
    v=(delta>1e-12).astype(np.int64)-(delta< -1e-12).astype(np.int64)+1
    r=(v@w).tolist()
    assert all(0<=u<=2*n for u in r)
    z=F(r[0],2*n)
    drop={}
    for h in sorted({a['q'] for a in T}):
        L=[a for a,t in enumerate(T) if t['q']!=h];A={k:l for l,k in enumerate(L)}
        B=[T[k] for k in L]
        J=[(A[u],A[v0]) for u,v0 in E if u in A]
        assert all(T[u]['q']==T[v0]['q'] for u,v0 in E)
        point=forecast(B,[X[k] for k in L],line[None,L])[0][0]
        u,v0=np.array(J).T
        diff=point[u]-point[v0];wt,den=weights(B,J)
        drop[h]=str(F(int(wt@(1+(diff>1e-12).astype(int)-(diff< -1e-12).astype(int))),2*den))
    rank=sum(y>=r[0] for y in r)
    g=[z>=F(56,100),min(map(F,drop.values()))>F(1,2),F(drop['q20'])>F(1,2),rank<=10]
    out=dict(main=str(z),den=2*n,scores=r,rank=rank,ties=r.count(r[0])-1,drop=drop,gates=g,hit=all(g))
    if real:
        cols={};P=v[0]
        def sub(K):
            if not K:return None
            J=[E[a] for a in K];w0,d0=weights(T,J)
            return [len(J),str(F(int(w0@P[K]),2*d0))]
        def report(k,idx):cols[k]=sub(list(idx))
        for tag in ['train','validation']:report(tag,(l for l,x in enumerate(i) if T[x]['split']==tag))
        for k in ['strict','prior']:report(k,(l for l,x in enumerate(i) if T[x][k]))
        report('ordinal',(l for l,(a,b) in enumerate(E) if T[a]['seg']==T[b]['seg']))
        report('common',(l for l,m in enumerate(G['common']) if m))
        for h in {a['h'] for a in T}:report(h,(l for l,x in enumerate(i) if T[x]['h']!=h))
        for a in [False,True]:
            for b in [False,True]:report('seen'+str(int(a))+str(int(b)),np.where(((N[i]>0)==a)&((N[j]>0)==b))[0])
        out.update(credits=P.tolist(),seen=N.tolist(),diagnostic=cols,predicted=S[0].tolist())
    return out
def testG():
    T=[dict(q=h,shape=[2,0]) for h in 'aabbcc']
    Y=np.array([[0,1,0,1,0,1]],dtype=np.int8)
    X=['*b','*c','*b','*a','*b','*a']
    v,n=forecast(T,X,Y);assert n[1]==0 and v[0,0]>v[0,1]
    Y[0,:2]^=1;assert np.array_equal(v[0,:2],forecast(T,X,Y)[0][0,:2])
    X[0]='*z';assert forecast(T,X,Y)[0][0,1]==v[0,1]
    assert not np.diff(forecast(T,['*']*6,Y)[0][0,:2])[0] and stock(1,0)==('*',)
    assert len(set(stock(4,2)))==16
def sim():
    check('lockG');V=get('maskG')
    for t in tags:
        for k in range(40):
            name='G'+t+str(k)
            if not (D/(name+'.json')).exists():put(name,{w:score(g,makeX(g,t,k),(t,k)) for w,g in V.items()})
        print(t,flush=True)
def once():
    V=get('maskG');X=admitted('G')
    put('resultG',{w:score(g,X[w],('real',),True) for w,g in V.items()})
if __name__=='__main__':
    safe();testG();{'sim':sim,'once':once,'test':lambda:None}[sys.argv[1]]()
