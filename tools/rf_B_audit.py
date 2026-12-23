"""Independent design, score equations and decision checks."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rf_B import *
def verify(t,n):
    z=t['draws'];assert len(z)==n
    m=sum(t['main']-v<=1e-10 for v,k in z)
    g=[t['main']>=.01,all(v>0 for v in t['omit'].values()),t['outside']>0,max(k for v,k in z)>0 and t['movable']>0,m+1<=(n+1)//20]
    assert t['gates']==g and t['ok']==all(g) and m+1==t['tail'] and sum(abs(t['main']-v)<=1e-10 for v,k in z)==t['ties']
def cols(X,I):
    V=X[I]
    keep=V.max(axis=0)!=V.min(axis=0)
    n=V.shape[0]
    a=np.sum(V[:,keep],axis=0)/n
    s=np.sqrt(np.einsum('ij,ij->j',V[:,keep]-a,V[:,keep]-a)/n)
    return (X[:,keep]-a)/s
def alternative(R,J,mode):
    Q=np.array([r['h'].partition('-')[0] for r in R])
    hand=mode=='hand';B=np.array([r['d'] for r in R]) if hand else Q
    keep=(Q!='q20') if mode=='outside' else np.ones(len(R),bool)
    XX=[];Z=[]
    for r in R:
        t=r['values'];a=t['a'];b=t['b'];u=t['u'];v=t['v'];z=t['N']
        XX.append([a,b,u,v,t['dx'],t['dy'],t['first'],t['last'],a**2,b**2,u**2,v**2,a/b,(a/b)**2,z,z!=0])
        Z.append([r['d'],r['section'],r['var'],r['kind'],t['initial']])
    Z=np.array(Z);P=[]
    for g in sorted(set(B[keep])):
        T=np.flatnonzero(keep&(B==g));blocked={R[i]['h'] for i in T}
        I=np.array([i for i,r in enumerate(R) if keep[i] and r['h'] not in blocked])
        if not len(I) or min(J[I])==max(J[I]):assert hand;continue
        H=Counter(R[i]['h'] for i in I)
        w=np.array([1/H[R[i]['h']] for i in I]);w*=len(I)/sum(w)
        X=np.column_stack([np.ones(len(R)),cols(np.array(XX,float),I)]+[z==t for z in Z.T for t in sorted(set(z[I]))])
        P.append((I,T,X,w))
    return P
def check_coeff(P,Y,C,N,coef):
    a=np.zeros(len(Y))
    if C is not None:
        ratio=np.zeros(len(Y));ratio[N>0]=C[N>0]/N[N>0]
        V=np.column_stack((C,C>=1,ratio))
    for (I,T,X,w),b in zip(P,coef,strict=True):
        if C is not None:X=np.column_stack([X,cols(V,I)])
        b=np.array(b);z=X@b
        v=.5+.5*np.tanh(z[I]/2)
        u=(w*(v-Y[I]))@X[I];u[1:]+=b[1:]
        assert np.linalg.norm(u)<1e-6 and np.isfinite(z).all()
        a[T]=z[T]
    return a
def loss(y,a):return (np.maximum(a,0)-a*y+np.log1p(np.exp(-abs(a))))/math.log(2)
def audit(w):
    R=get('baseB')[w];Y=np.array(get('outcomes')[w],float);z=get('outB'+w);verify(z,199)
    N=np.array([r['values']['N'] for r in R]);C=np.array(z['letters'])
    assert np.all((0<=C)&(C<=N))
    for mode in ['hand','outside','main']:
        t=z[mode+'_fit'];P=alternative(R,Y,mode)
        b=check_coeff(P,Y,None,N,t['bc']);a=check_coeff(P,Y,C,N,t['ac'])
        assert np.allclose(b,t['base'],rtol=0,atol=1e-7) and np.allclose(a,t['added'],rtol=0,atol=1e-7)
        if mode=='hand':continue
        H=group([i for I,T,X,W0 in P for i in T],lambda i:R[i]['h'])
        D0=loss(Y,b)-loss(Y,a);avg={h:float(sum(D0[L])/len(L)) for h,L in H.items()}
        assert abs(mean(avg.values())-z[mode])<1e-9 and max(abs(v-t['sheet'][k]) for k,v in avg.items())<1e-9
    assert set(z['omit'])==set(H)|set(map(q,H))
    for k,v in z['omit'].items():assert abs(mean(x for h,x in avg.items() if k not in (h,q(h)))-v)<1e-9
    G=defaultdict(list)
    for i,r in enumerate(R):G[r['h'],N[i]].append(i)
    assert z['movable']==sum(len(L) for L in G.values() if np.ptp(C[L]))
    rand=rng('rfB','disrupt',w,None)
    for (v,m),coef in zip(z['draws'],z['cert'],strict=True):
        a=C.copy()
        for L in G.values():
            t=C[L].tolist();rand.shuffle(t);a[L]=t
        assert sum(C!=a)==m
        d=loss(Y,b)-loss(Y,check_coeff(P,Y,a,N,coef))
        u=mean(float(sum(d[L])/len(L)) for L in H.values())
        assert abs(v-u)<1e-9 and (v>=z['main']-1e-10)==(u>=z['main']-1e-10)
def fixture():
    fixtures()
    for i in [0,1,2]:
        v=np.array([-9.,-.1,0.,1.,9.]);y=(np.arange(5)%2+i)%2
        assert np.allclose(loss(y,v),-terms(y,v))
if __name__=='__main__':
    safe()
    if sys.argv[1]=='test':fixture()
    else:
        check('lockB')
        if sys.argv[1]=='cal':
            C=sims()
            for w,M in C.items():
                for V in M:
                    for t in V:verify(t,39)
            out=gates(C,2,20);put('gateB',out);print(out)
        elif sys.argv[1]=='real':
            for w in W:audit(w)
            put('auditB',{'ok':True})
        else:raise ValueError
