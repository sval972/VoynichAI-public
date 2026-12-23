"""Held-gathering break recovery. Only explicit layout features and internal counts."""
import os,sys
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from mo_B import fit,sigmoid,terms
from rf_join import *
def project(stage):
    check('scopeB');R,L,Y=collect(frame,stage)
    assert L==get('exposureB') and Y==get('outcomes')
    for w,U in R.items():
        assert [dict(u,values={k:v for k,v in u['values'].items() if k not in ('initial','pf')}) for u in U]==get('maskB')[w]
    return R
def encode(R):
    x=[];z=[]
    for r in R:
        v=r['values'];a,b,u,l=[v[k] for k in ('a','b','u','v')]
        x.append([a,b,u,l,v['dx'],v['dy'],v['first'],v['last'],a*a,b*b,u*u,l*l,a/b,(a/b)**2,v['N'],int(v['N']>0)])
        z.append([r['d'],r['section'],r['var'],r['kind'],v['initial']])
    return np.array(x,float),np.array(z)
def features(C,N):
    return np.column_stack([C,C>0,np.divide(C,N,out=np.zeros(len(C)),where=N>0)])
def std(X,tr):
    keep=np.ptp(X[tr],axis=0)>0
    A=X[:,keep]
    return (A-A[tr].mean(0))/A[tr].std(0)
def plan(R,y,drop=False,hand=False):
    X,Z=encode(R);H=np.array([r['h'] for r in R]);Q=np.array([q(h) for h in H])
    V=Z[:,0] if hand else Q
    use=Q!='q20' if drop else np.ones(len(y),bool)
    P=[];base=np.zeros(len(y));missing={}
    for g in sorted(set(V[use])):
        te=np.flatnonzero(use&(V==g));deny=set(H[te])
        tr=np.array([i for i in np.flatnonzero(use) if H[i] not in deny],int)
        if not len(tr) or np.ptp(y[tr])==0:
            if hand:missing[str(g)]='unsupported';continue
            raise ValueError
        assert not set(H[te])&set(H[tr])
        levels=[np.unique(a[tr]) for a in Z.T]
        missing[str(g)]=[sorted(map(str,set(a[te])-set(b))) for a,b in zip(Z.T,levels)]
        A=np.column_stack([np.ones(len(y)),std(X,tr)]+[a[:,None]==b for a,b in zip(Z.T,levels)])
        c=Counter(H[tr]);w=np.array([len(tr)/(len(c)*c[h]) for h in H[tr]])
        T=A[tr];U=A[te];b=fit(T,y[tr],w)
        base[te]=U@b
        P.append((tr,te,w,T,U,b))
    return P,base,missing
def plus(T,y,w,b):
    beta=np.pad(b,(0,T.shape[1]-len(b)))
    def obj(k):return w@np.logaddexp(0,(1-2*y)*(T@k))+.5*k[1:]@k[1:]
    for _ in range(60):
        p=sigmoid(T@beta)
        g=T.T@(w*(p-y));g[1:]+=beta[1:]
        if np.linalg.norm(g)<1e-8:break
        M=T.T@((p*(1-p)*w)[:,None]*T)
        M.flat[::len(beta)+1]+=1;M[0,0]-=1
        d=np.linalg.solve(M,g)
        if max(abs(g))>1e-5:
            a=obj(beta)
            for _ in range(50):
                if obj(beta-d)<=a-1e-4*(d@g):break
                d*=.5
            else:raise ArithmeticError
        beta-=d
    v=(1-2*y)
    u=np.einsum('ij,i->j',T,w*v*np.exp(-np.logaddexp(0,-v*(T@beta))))
    u[1:]+=beta[1:]
    assert np.linalg.norm(u)<2e-7
    return beta
def prediction(plan0,N,C,y,save):
    P,base,_=plan0
    z=np.zeros(len(y));co=[]
    F0=features(C,N)
    for tr,te,w,T,U,b in P:
        a=std(F0,tr)
        beta=plus(np.column_stack([T,a[tr]]),y[tr],w,b)
        z[te]=np.column_stack([U,a[te]])@beta
        if save:co.append(beta.tolist())
    assert np.isfinite(z).all() and np.isfinite(terms(y,z)).all()
    return z,co
def prepare(R,y):
    N=np.array([r['values']['N'] for r in R])
    P=[plan(R,y,k) for k in (False,True)]
    return N,P
def score(R,y,C,plans,w,case=None):
    N,P=plans;real=case is None
    ids=list(range(len(y)))
    H=group(ids,lambda i:R[i]['h'])
    Z={};groups0=list(group(ids,lambda i:(R[i]['h'],N[i])).values())
    for k,p in zip(['main','outside'],P):
        a,co=prediction(p,N,C,y,real);b=p[1]
        d=terms(y,a)-terms(y,b)
        V={h:float(d[L].mean()) for h,L in H.items() if k=='main' or q(h)!='q20'}
        Z[k]=mean(V.values())
        if real:Z[k+'_fit']=dict(base=b.tolist(),added=a.tolist(),bc=[t[-1].tolist() for t in p[0]],ac=co,unknown=p[2],sheet=V)
        if k=='main':
            Z['omit']={t:mean(v for h,v in V.items() if t not in (h,q(h))) for t in sorted(set(V)|set(map(q,V)))}
    r=rng('rfB','disrupt',w,case)
    movable=sum(len(z) for z in groups0 if len(set(C[z]))>1)
    obs=Z['main'];a0=terms(y,P[0][1])
    draws=[];cert=[]
    for _ in range(199 if real else 39):
        X=C.copy()
        for z in groups0:
            t=z.copy();r.shuffle(t);X[z]=C[t]
        a,co=prediction(P[0],N,X,y,real)
        if real:cert.append(co)
        v=terms(y,a)-a0
        draws.append([mean(float(v[L].mean()) for L in H.values()),int(np.sum(C!=X))])
    n=1+sum(d>=obs-1e-10 for d,m in draws)
    cuts=[obs>=.01,min(Z['omit'].values())>0,Z['outside']>0,movable>0 and max(m for d,m in draws)>0,20*n<=1+len(draws)]
    if real:Z.update(letters=C.tolist(),cert=cert)
    return dict(Z,draws=draws,movable=movable,tail=n,ties=sum(abs(d-obs)<=1e-10 for d,m in draws),ok=all(cuts),gates=cuts)
def generate(R,y,i,c):
    V=[]
    for j,r in enumerate(R):
        v=r['values']
        shift=rng('rfB',i,r['h']).choice([-15,15])
        p=[60,120 if 2*v['a']<v['b'] else 30,650 if y[j] else 25][c]+shift
        gen=rng('rfB',i,key(r))
        V.append(sum(gen.randrange(1000)<p for _ in range(v['N'])))
    return np.array(V)
def calibrate():
    if not (D/'baseB.json').exists():
        start('baseB');put('baseB',project(1))
    R=get('baseB')
    for w,U in R.items():
        y=np.array(get('outcomes')[w],float);P=prepare(U,y)
        for i in range(20):
            k='sim'+w+str(i)
            if (D/(k+'.json')).exists():
                assert len(get(k))==3
                continue
            put(k,[score(U,y,generate(U,y,i,c),P,w,(i,c)) for c in range(3)])
            print(w,i,flush=True)
def sims():return {w:[get('sim'+w+str(i)) for i in range(20)] for w in W}
def measure():
    check('preB');start('measureB');R=project(2)
    for w,U in R.items():
        C=np.array([r['values'].pop('pf') for r in U])
        assert U==get('baseB')[w]
        y=np.array(get('outcomes')[w],float);N,P=prepare(U,y)
        z=score(U,y,C,(N,P),w)
        hand=plan(U,y,hand=True);pred,co=prediction(hand,N,C,y,True)
        z['hand_fit']=dict(added=pred.tolist(),base=hand[1].tolist(),ac=co,bc=[x[-1].tolist() for x in hand[0]],unknown=hand[2])
        put('outB'+w,z)
def fixtures():
    testB()
    R=[dict(p='p',n=i,h='q%d-1'%(i//8),d='1',section='S',var='B',kind='P0',
       values=dict(a=i+5,b=i+8,u=i%4+4,v=7,dx=1,dy=0,first=2,last=3,initial='z' if i==0 else 'a',N=i%3)) for i in range(32)]
    y=np.arange(32)%2+0.;C=np.array([i%2 if i%3 else 0 for i in range(32)])
    def at(Y):
        P=plan(R,Y);return P[1][:8],prediction(P,np.arange(32)%3,C,Y,False)[0][:8]
    t=at(y);y[:8]=1-y[:8];R[2].update(end=True,loc='*',serial=11)
    assert np.allclose(t,at(y),atol=1e-12)
    R[0]['values']['a']=888
    assert np.allclose(np.array(t)[:,1:],np.array(at(y))[:,1:])
if __name__=='__main__':
    safe()
    if sys.argv[1]=='test':fixtures()
    else:
        check('lockB')
        if sys.argv[1]=='cal':calibrate()
        elif sys.argv[1]=='measure':measure()
        else:raise ValueError
