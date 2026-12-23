import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sp_base import *
import sp_bframe
def prep(G):
    T=G['T'];runs=G['runs'];win=[c[i:i+4] for c in runs for i in range(len(c)-3)]
    assert sum(runs,[])==list(range(len(T)))
    sheets=group(range(len(win)),lambda j:T[win[j][0]]['h'])
    weights=[1/len(sheets[T[K[0]]['h']])/len(sheets) for K in win]
    assert abs(sum(weights)-1)<1e-10
    return win,sheets,weights
def generate(G,arm,k):
    r=rng('BB',arm,k);V=[]
    for c in G['runs']:
        hi=r.randrange(2)
        for j,i in enumerate(c):
            if j and r.random()<.2:hi=1-hi
            p=dict(null=.22,plant=.37 if hi else .07,drift=.10+.24*j/(len(c)-1))[arm]
            V.append([int(r.random()<p) for _ in G['T'][i]['pairs']])
    return V
def fit(G,Y,exclude=None):
    T=G['T'];M=max(max(t['pairs']) for t in T)+1
    use=[i for i,t in enumerate(T) if t['q']!=exclude]
    folds=group(use,lambda i:T[i]['q'])
    N=[0]*M;C=[0]*M;H={};P={};loss={}
    for q0,K in folds.items():
        n=[0]*M;c=[0]*M
        for i in K:
            for j,v in zip(T[i]['pairs'],Y[i],strict=True):
                assert v in (0,1,-1)
                n[j]+=1;N[j]+=1;c[j]+=v==1;C[j]+=v==1
        H[q0]=n,c
    for q0,K in folds.items():
        n,c=H[q0];u=(1+sum(C)-sum(c))/(2+sum(N)-sum(n))
        L=[(b-d+20*u)/(a-y+20) for a,b,y,d in zip(N,C,n,c)]
        brier=lambda N,C:sum((a-x)*t*t+x*(1-t)**2 for a,x,t in zip(N,C,L))
        loss[q0]=[(brier(N,C)-brier(n,c))/(sum(N)-sum(n)),brier(n,c)/sum(n)]
        for i in K:P[i]=mean(L[j] for j in T[i]['pairs'])
    return [P.get(i) for i in range(len(T))],loss
def effects(V):
    a,b,c,d=V
    x=((a-b)**2+(b-c)**2+(c-d)**2)/6
    y=((a-c)**2+(b-d)**2)/4
    return (1.6*y-x-.3*(a-d)**2,y-x)
def residual(Y,P,doubt=False):
    return [(y.count(1)+int(doubt)*y.count(-1))/len(y)-p if p is not None else None for y,p in zip(Y,P)]
def shuffle(G,key,d):
    r=rng('shuffleB',key,d);I=list(range(len(G['T'])))
    for c in G['runs']:
        t=c[1:-1];r.shuffle(t)
        for i,j in zip(c[1:-1],t):I[i]=j
    return I
def result(G,Y,key,n):
    W0,H,U=prep(G);T=G['T'];P,loss=fit(G,Y);R=residual(Y,P)
    V=[effects([R[i] for i in k]) for k in W0]
    means={h:[mean(V[i][d] for i in J) for d in [0,1]] for h,J in H.items()}
    z,b=[mean(x[d] for x in means.values()) for d in [0,1]]
    omit={v:mean(x[0] for h,x in means.items() if v not in (q(h),h)) for v in set(H)|set(map(q,H))}
    Z=[]
    for d in range(n):
        I=shuffle(G,key,d);r=[R[i] for i in I]
        Z.append(sum(u*effects([r[i] for i in k])[0] for u,k in zip(U,W0)))
    g=[z>=.0004,b>0,min(omit.values())>0,20*(1+sum(t>=z-1e-12 for t in Z))<=n+1]
    return dict(main=z,raw=b,drop=omit,ref=Z,gates=g,hit=all(g),P=P,loss=loss)
def sub(G,Y,out,common):
    T=G['T'];K,H,_=prep(G);R=residual(Y,out['P'])
    P,L=fit(G,Y,'q20')
    def score(A,V=R):
        Z=group(A,lambda a:T[a[0]]['h'])
        return [len(A),len(Z),*[mean(mean(effects([V[i] for i in k])[d] for k in J) for J in Z.values()) for d in range(2)]]
    z={tag:score([k for k in K if all(T[i][tag] for i in k)]) for tag in ('strict','body')}
    z['disjoint']=score([c[j:j+4] for c in G['runs'] for j in range(0,len(c)-3,4)])
    z['common']=score([k for k in K if T[k[0]]['a'] in common])
    z['doubt']=score(K,residual(Y,out['P'],True))
    z['refit']=score([k for k in K if T[k[0]]['q']!='q20'],residual(Y,P))
    return dict(diagnostics=z,offP=P,loss=L,uncertain=sum(y.count(-1) for y in Y))
def fixture():
    for a,b in [(2,1),(-.3,.11),(1,0)]:assert abs(effects([a+i*b for i in range(4)])[0])<1e-12
    for n in range(4,9):
        X=list(range(n));X[1]=8;K=[list(range(i,i+4)) for i in range(n-3)]
        for t in itertools.permutations(X[1:-1]):
            V=[X[0],*t,X[-1]]
            u=[]
            for k in K:
                a=[V[i] for i in k];L=[mean((x-y)**2/2 for x,y in zip(a,a[j:])) for j in [1,2,3]]
                assert abs(effects(a)[0]-(1.6*L[1]-L[0]-.6*L[2]))<1e-12
                u.append(a)
            assert all(x[1:]==y[:-1] for x,y in zip(u,u[1:]))
    G=dict(T=[dict(pairs=[0,1],q=h) for h in ('x','x','y','z')])
    P=fit(G,[[1,1],[0,0],[1,0],[0,0]])[0]
    assert P[:2]==fit(G,[[0,0],[0,1],[1,0],[0,0]])[0][:2]
def sim():
    check('lockB')
    for arm in ('null','plant','drift'):
        for k in range(40):
            name='simB'+arm+str(k)
            if (D/(name+'.json')).exists():continue
            put(name,{w:result(G,generate(G,arm,k),(arm,k),39) for w,G in get('graphB').items()})
        print(arm,[sum(all(get('simB'+arm+str(k))[w]['hit'] for w in ww) for k in range(40)) for ww in [('IT',),('ZL',),W]],flush=True)
def native():
    check('lockB','auditB')
    if not get('calB')['passed']:raise ValueError('calibration hold')
    start('B');Y=sp_bframe.B(True);put('valuesB',Y)
    V=get('graphB')
    common=set.intersection(*({G['T'][k[0]]['a'] for k in prep(G)[0]} for G in V.values()))
    z={}
    for w,G in V.items():
        a=result(G,Y[w],'actual',199)
        z[w]=dict(a,**sub(G,Y[w],a,common))
    put('resultB',z)
if __name__=='__main__':
    safe();fixture();{'test':lambda:None,'sim':sim,'once':native}[sys.argv[1]]()
