"""E2432. Independent opening-only logistic forecasts and fixed held contrasts."""
import os,sys,math
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
from statistics import mean
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from mo_extent import *
class Collapsed(Exception):pass
def encode(R,tr):
    X=np.array([[r[k] for k in ('chars','width','segments','doubt','certain','n','top')] for r in R],float)
    X=np.column_stack((X,X[:,[0,1,2,5]]**2))
    X=X[:,np.ptp(X[tr],axis=0)>0]
    X=(X-X[tr].mean(0))/X[tr].std(0)
    Z=[np.ones(len(R)),X]
    for k in ('loc','kind','d','section','var'):
        V=np.array([r[k] for r in R])
        Z.append(V[:,None]==np.unique(V[tr])[None,:])
    return np.ascontiguousarray(np.column_stack(Z))
def design(R,drop=False):
    H=[r['h'] for r in R];Q=np.array([q(h) for h in H])
    mask=np.array([r['y'] is not None for r in R])&((Q!='q20') if drop else True)
    out=[]
    for b in sorted(set(Q[mask] if drop else Q)):
        tr=np.flatnonzero(mask&(Q!=b));te=np.flatnonzero((Q==b)&(mask if drop else True))
        assert set(H[i] for i in tr).isdisjoint(H[i] for i in te)
        c=Counter(H[i] for i in tr)
        w=np.array([len(tr)/(len(c)*c[H[i]]) for i in tr])
        X=encode(R,tr)
        out.append((tr,te,w,X[tr],X[te]))
    return out
def sigmoid(z):
    v=np.exp(-abs(z));return np.where(z>=0,1,v)/(1+v)
def fit(X,y,w):
    if np.ptp(y)==0:raise Collapsed
    b=np.zeros(X.shape[1]);idx=np.diag_indices(len(b))
    def loss(b):return w@np.logaddexp(0,(1-2*y)*(X@b))+.5*(b[1:]@b[1:])
    for _ in range(60):
        a=sigmoid(X@b)
        g=X.T@(w*(a-y));g[1:]+=b[1:]
        if max(abs(g))<1e-9:break
        h=(X.T*(w*a*(1-a)))@X
        h[idx]+=1;h[0,0]-=1
        step=np.linalg.solve(h,g)
        if max(abs(g))>.00001:
            old=loss(b)
            for j in range(40):
                if loss(b-step)<=old-.0001*(step@g):break
                step*=.5
            else:raise ValueError
        b-=step
    # Independent residual via signed labels and stable log sigmoid.
    v=1-2*y
    resid=np.einsum('ij,i->j',X,w*v*np.exp(-np.logaddexp(0,-v*(X@b))))
    resid[1:]+=b[1:]
    assert np.isfinite(b).all() and np.linalg.norm(resid)<2e-7
    return b
def predict(plan,y,L=None,retain=False):
    z=np.zeros(len(y));evidence=[]
    if L is not None:
        # All 25 coordinates are fixed. Columns absent from fitting have zero coefficient.
        A=np.eye(len(ABC))[L]
    for tr,te,w,X,U in plan:
        if L is None:d=X;u=U
        else:
            keep=A[tr].any(0)
            d=np.column_stack([X,A[tr][:,keep]]);u=np.column_stack([U,A[te][:,keep]])
        b=fit(d,y[tr],w)
        z[te]=u@b
        if retain:evidence.append(b.tolist())
    return z,evidence
def marks(R,case):
    c,j=case;letters=[];Y=[]
    for r in R:
        b=rng('B',j,key(r),'letter').random()<( (.8 if r['segments']>=8 else .2) if c==2 else .5)
        u=rng('B',j,r['h'],'sheet').choice([-.5,.5])
        eta=-.5+.08*(r['segments']-8)+.5*r['top']+u+(2 if b else -2)*(c==1)
        Y.append(float(rng('B',j,key(r),'response').random()<1/(1+math.exp(-eta))))
        letters.append(int(b))
    return np.array(Y),np.array(letters)
def groups(R):
    G=defaultdict(list)
    for i,r in enumerate(R):
        if r['y']!=None:G[r['h'],(r['width']>3)+(r['width']>5)].append(i)
    return list(G.values())
def terms(y,z):return -np.logaddexp(0,(1-2*y)*z)/math.log(2)
def weight(R,ids):
    H=Counter(R[i]['h'] for i in ids)
    return np.array([1/(len(H)*H[R[i]['h']]) for i in ids])
def panel(R,plans,w,case=None,L=None):
    real=case is None
    if real:y=np.array([float(r['y'] or 0) for r in R])
    else:y,L=marks(R,case)
    ids=[i for i,r in enumerate(R) if r['y']!=None]
    outside=[i for i in ids if q(R[i]['h'])!='q20']
    def static(i):return R[i]['h']
    ww=weight(R,ids)
    t={};C=[]
    try:
        for mode,P,u in zip(['all','outside'],plans,[ids,outside]):
            b,coef=predict(P,y,retain=real);a,extra=predict(P,y,L,real)
            d=terms(y,a)-terms(y,b)
            t[mode]=float(weight(R,u)@d[u])
            if real:t[mode+'_pred']=dict(ids=u,base=b.tolist(),added=a.tolist(),coef=coef,extra=extra)
            if mode=='all':base=b;delta=d
        H=set(map(static,ids))
        for k in sorted(H|set(map(q,H))):
            m=[i for i in ids if k not in (static(i),q(static(i)))]
            t.setdefault('omit',{})[k]=float(weight(R,m)@delta[m])
        G=groups(R)
        movable=sum(len(b) for b in G if len(set(L[b]))>1)
        rand=rng('B','shuffle',w,case)
        for _ in range(199 if real else 39):
            V=L.copy()
            for cell in G:
                order=cell.copy();rand.shuffle(order);V[cell]=L[order]
            z,_=predict(plans[0],y,V)
            C.append([float(ww@(terms(y,z)-terms(y,base))[ids]),int(sum(V!=L))])
        ties=sum(abs(v-t['all'])<=1e-10 for v,_ in C)
        tail=1+sum(v>=t['all']-1e-10 for v,_ in C)
        gates=[t['all']>=.01,min(t['omit'].values())>0,t['outside']>0,20*tail<=len(C)+1,movable>0 and any(n for _,n in C)]
        t.update(gates=gates,ok=all(gates),tail=tail,ties=ties,movable=movable,changed=C,collapsed=False)
        if real:t['indices']=L.tolist()
        return t
    except Collapsed:
        if real:raise
        return dict(collapsed=True,ok=False,gates=[False]*5)
def prep(R):return design(R),design(R,True)
def simulate():
    M=get('maskB')
    for w,R in M.items():
        plans=prep(R)
        for c in range(3):
            for i in range(20):
                name='simB%s%d_%02d'%(w,c,i)
                if (D/(name+'.json')).exists():
                    assert get(name)['id']==[w,c,i]
                    continue
                put(name,{'id':[w,c,i],'receipt':panel(R,plans,w,(c,i))})
                if i%5==4:print(w,c,i,flush=True)
def measure():
    check('preB');start('measureB')
    M,L,A=collect(frame,True)
    assert M==get('maskB') and get('exposureB')==L
    for w,R in M.items():
        put('outB'+w,panel(R,prep(R),w,L=np.array([ABC.index(x) for x in A[w]])))
def test_model():
    testB()
    R=[dict(h='q%d-1'%(i//6),n=i+1,y=i%2,loc='x',kind='P0',d='1',section='H',var='A',p=str(i),
         top=int(i==0),segments=i+2,width=i%7+1,chars=2*i+7,certain=i+1,doubt=0) for i in range(24)]
    y=np.arange(len(R))%2;L=y.copy();L[0]=24
    z=predict(design(R),y,L)[0]
    C=[dict(t,y=1-t['y']) if i<6 else t for i,t in enumerate(R)]
    t=y.copy();t[:6]=1-t[:6]
    assert np.array_equal(z[:6],predict(design(C),t,L)[0][:6])
    C[1].update(width=100000,d='X')
    assert z[0]==predict(design(C),t,L)[0][0]
    assert not panel(R,prep(R),'toy',(1,4))['collapsed']
if __name__=='__main__':
    safe()
    if sys.argv[1]=='test':test_model()
    else:
        check('scopeB');check('lockB')
        if sys.argv[1]=='cal':simulate()
        elif sys.argv[1]=='measure':measure()
        else:raise ValueError
