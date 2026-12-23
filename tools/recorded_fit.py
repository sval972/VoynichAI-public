"""E2416 fixed pairwise comparison. No data reader."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np
import math
from itertools import combinations
from collections import Counter,defaultdict
ABC='abcdefghijklmnopqrstuvxyz'
CODE={x:i for i,x in enumerate(ABC)}
K=len(ABC)
P=15+3*K
PEN=(.001,.01,.1,1.)
MODES=('base','contact','displaced')

def need(t):
    if not t:raise ValueError('integrity')

def features(words,rank):
    need(len(words)>=3 and 0<=rank<=1 and all(type(a)==str and a for a in words))
    m=len(words)-1
    n=list(map(len,words))
    L=[CODE[x[-1]] for x in words[:-1]]
    R=[CODE[x[0]] for x in words[1:]]
    l,r=[np.bincount(k,minlength=K) for k in (L,R)]
    base=np.concatenate(([rank,rank*rank,sum(n),n[0],n[-1]],
        np.bincount([min(10,u)-1 for u in n],minlength=10),
        np.bincount([CODE[x] for w in words for x in w],minlength=K),l,r))
    need(len(base)==P)
    def contacts(B):
        mat=np.bincount([a*K+b for a,b in zip(L,B,strict=True)],minlength=K*K).reshape(K,K)
        need(np.array_equal(mat.sum(0),r) and np.array_equal(mat.sum(1),l))
        return ((mat-np.outer(l,r)/m)/math.sqrt(m)).ravel()
    return base,contacts(R),contacts(R[1:]+R[:1])

def paired(bank,pairs,meta,labels):
    # No labels in the bank. No metadata except sheet and fold used by the estimator.
    matrix=[np.stack([bank[i][k]-bank[j][k] for i,j in pairs]) for k in range(3)]
    need(all(meta[i]==meta[j] and labels[i]+labels[j]==1 and i!=j for i,j in pairs))
    h=np.array([meta[i][0] for i,j in pairs])
    f=np.array([meta[i][1] for i,j in pairs])
    y=np.array([labels[i] for i,j in pairs],dtype=float)
    need(set(f)==set(range(5)) and set(y)<={0.,1.})
    need(all(len(set(f[h==q]))==1 for q in set(h)))
    return matrix,h,f,y

def weights(h):
    _,ix,count=np.unique(h,return_inverse=True,return_counts=True)
    return 1./(len(count)*count[ix])

def prepare(matrix,mode,i,j,w):
    X=matrix[0]
    sig=np.sqrt(w @ np.square(X[i]))
    ok=sig>0
    def selected(u):
        return X[np.ix_(u,ok)]/sig[ok]
    a,b=selected(i),selected(j)
    if mode:
        Y=matrix[mode]
        use=np.any(Y[i]!=0,axis=0)
        a=np.column_stack((a,Y[np.ix_(i,use)]))
        b=np.column_stack((b,Y[np.ix_(j,use)]))
    return a,b

def fit(X,y,w,pen):
    theta=np.zeros(X.shape[1])
    if not len(theta):return theta,0.,0
    def loss(t):
        z=X@t
        return np.logaddexp(0.,(1.-2.*y)*z)@w+pen*.5*(t@t)
    for step in range(70):
        z=X@theta
        q=np.exp(-np.logaddexp(0.,-z))
        grad=X.T@(w*(q-y))+pen*theta
        g=float(np.max(np.abs(grad)))
        if g<=1e-10:return theta,g,step
        A=X.T@((w*q*(1-q))[:,None]*X)
        A.flat[::len(theta)+1]+=pen
        direction=np.linalg.solve(A,grad)
        old=loss(theta)
        slope=grad@direction
        t=1.
        while loss(theta-t*direction)>old-1.e-4*t*slope+1e-15:
            t*=.5
            need(t>=2.**-32)
        theta-=t*direction
    raise ValueError('convergence')

def outer(data,test):
    matrix,h,f,y=data
    i,j=np.where(f!=test)[0],np.where(f==test)[0]
    w=weights(h[i])
    result=[]
    proof=[]
    for mode in range(3):
        totals=np.zeros(len(PEN))
        mass=0
        checks=[]
        for k in range(5):
            if k==test:continue
            a,b=i[f[i]!=k],i[f[i]==k]
            wa,wb=weights(h[a]),weights(h[b])
            u,v=prepare(matrix,mode,a,b,wa)
            n=len(set(h[b]))
            for r,pen in enumerate(PEN):
                theta,g,steps=fit(u,y[a],wa,pen)
                checks.append((g,steps))
                totals[r]+=n*(wb@np.logaddexp(0.,(1.-2*y[b])*(v@theta)))
            mass+=n
        need(mass==len(set(h[i])))
        best=min(range(len(PEN)),key=lambda r:(totals[r],-PEN[r]))
        u,v=prepare(matrix,mode,i,j,w)
        theta,g,steps=fit(u,y[i],w,PEN[best])
        checks.append((g,steps))
        result.append(v@theta)
        proof.append(dict(penalty=PEN[best],validation=(totals/mass).tolist(),columns=int(u.shape[1]),
                     max_gradient=max(t[0] for t in checks),max_steps=max(t[1] for t in checks)))
    return j,np.column_stack(result),proof

def predict(data):
    z=np.full((len(data[-1]),3),np.nan)
    logs=[]
    for k in range(5):
        j,val,proof=outer(data,k)
        need(np.isnan(z[j]).all())
        z[j]=val
        logs.append(proof)
    need(np.isfinite(z).all())
    return z,logs

def metrics(h,y,z):
    losses=np.logaddexp(0.,(1.-2*y[:,None])*z)/np.log(2.)
    acc=0.5*(np.sign((2*y[:,None]-1)*z)+1)
    sheets=sorted(set(h))
    def cols(mask):
        u=losses[mask].mean(0)
        return [*u,*acc[mask].mean(0),u[0]-u[1],u[2]-u[1]]
    A=np.array([cols(h==t) for t in sheets])
    m=A.mean(axis=0)
    omit=(A.sum(axis=0)-A)/(len(sheets)-1)
    decision=[bool(m[6]>=.01),bool(m[7]>0),bool(np.min(omit[:,6])>0),bool(np.min(omit[:,7])>0)]
    return sheets,A,m,omit,decision

def evaluate(data,split=None):
    z,proof=predict(data)
    _,h,f,y=data
    keys,a,m,omit,c=metrics(h,y,z)
    out=dict(mean=m.tolist(),criteria=c,passed=all(c),min_drop=np.min(omit[:,6:],axis=0).tolist(),
             max_gradient=max(v['max_gradient'] for arr in proof for v in arr))
    if split is not None:
        ids=np.random.Generator(np.random.PCG64(24162026)).integers(0,len(a),(2000,len(a)))
        out.update(fits=proof,sheet={str(k):v.tolist() for k,v in zip(keys,a)},
          drop={str(k):v.tolist() for k,v in zip(keys,omit)},
          ranges=np.sort(a[ids].mean(1),axis=0)[[50,1949]].tolist(),
          splits={t:metrics(h[split==t],y[split==t],z[split==t])[2].tolist() for t in sorted(set(split))})
    return out,z

def invented(law,rep):
    need(law in (0,1,2))
    rng=np.random.Generator(np.random.PCG64([2416,20261221,law,rep]))
    def sign():return 1 if rng.random()<.5 else -1
    def letter(z):return 'a' if z>0 else 'b'
    bank,meta,labels,pairs={},{},{},[]
    for h in range(40):
        for face in range(2):
            for m in (4,6,8):
                ids=[]
                for j in range(6):
                    i=len(bank)
                    ids.append(i)
                    L=rng.permutation([-1,1]*(m//2))
                    R=rng.permutation([-1,1]*(m//2))
                    T=sign()
                    eta=.7*T
                    if law==0:eta+=1.25*float(L@R)/math.sqrt(m)
                    if law==2:
                        U=sign()
                        if rng.random()<.8:R=U*L
                        eta+=1.4*U
                    strings=[('c' if z==0 else letter(R[z-1]))+('c' if T==1 else '')+
                             ('c' if z==m else letter(L[z])) for z in range(m+1)]
                    bank[i]=features(strings,((m-4)*3+j)/17)
                    meta[i]=(h,h%5)
                    labels[i]=int(rng.random()<1/(1+math.exp(-eta)))
                pairs.extend((i,j) for i,j in combinations(ids,2) if labels[i]!=labels[j])
    return paired(bank,pairs,meta,labels)
