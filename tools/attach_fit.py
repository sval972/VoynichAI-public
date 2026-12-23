"""No address access. One fixed contrast design and nested ridge log score."""
import os
for n in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[n]='1'
import numpy as np
from collections import Counter
from itertools import combinations
ABC='abcdefghijklmnopqrstuvxyz'
D=len(ABC)
PEN=(1,10,100)
def need(v):
    if not v:raise ValueError('fit integrity')
def unit(t):
    v=np.zeros(D)
    v[ABC.index(t)]=1
    return v
def design(x):
    (a,b),u,v=x
    need(a<b)
    def site(z):
        length,end,sec,last,p,ch=z
        need(3<=length<=10 and sec in (0,1) and last in (0,1) and 0<=p<=1)
        n=np.zeros(10)
        n[length-1]=1
        return np.r_[n,unit(end),sec,last,p],unit(ch)
    f,g=site(u)
    h,i=site(v)
    r=np.r_[unit(a)-unit(b),1.]
    return np.outer(r,f-h).ravel(),np.outer(r,g-i).ravel()
def matrices(inputs):
    a,b=map(np.stack,zip(*(design(x) for x in inputs)))
    return a,np.hstack([a,b])
def sigmoid(z):return np.exp(-np.logaddexp(0.,-z))
def bits(y,z):return np.logaddexp(0.,(1.-2.*y)*z)/np.log(2.)
def equal(loss,h):
    return np.stack([loss[h==q].mean(0) for q in sorted(set(h))]).mean(0)

def fit(X,y,pen):
    """Bohning quadratic majorizer. Batched RHS, original-coordinate score check."""
    n,p=X.shape
    need(y.ndim==2 and len(y)==n and np.isfinite(X).all() and np.isin(y,[0,1]).all())
    if not p:return np.zeros((0,y.shape[1])),0.
    H=.25*(X.T@X)
    H.flat[::p+1]+=pen
    inv=np.linalg.solve(H,X.T)
    z=np.zeros_like(y,float)
    for step in range(201):
        theta=inv@(y-sigmoid(z)+.25*z)
        z=X@theta
        if step%5==0:
            g=X.T@(sigmoid(z)-y)+pen*theta
            err=float(np.max(np.abs(g)))
            if err<=1e-8:return theta,err
    # Positive definite exact Newton steps for any remaining slow columns.
    for i in range(y.shape[1]):
        for _ in range(30):
            q=sigmoid(X@theta[:,i])
            g=X.T@(q-y[:,i])+pen*theta[:,i]
            if np.max(abs(g))<1e-9:break
            H=X.T@((q*(1-q))[:,None]*X)
            H.flat[::p+1]+=pen
            theta[:,i]-=np.linalg.solve(H,g)
    err=float(abs(X.T@(sigmoid(X@theta)-y)+pen*theta).max())
    need(err<=1e-8)
    return theta,err

def fitted(X,y,f,h):
    need(set(f)==set(range(5)) and all(len(set(f[h==s]))==1 for s in set(h)))
    z=np.full_like(y,np.nan,dtype=float)
    choices=[]
    tests={}
    worst=0.
    for j,k in combinations(range(5),2):
        i=(f!=j)&(f!=k)
        use=np.any(X[i]!=0,axis=0)
        train=np.ascontiguousarray(X[i][:,use])
        for p in PEN:
            t,g=fit(train,y[i],p)
            worst=max(worst,g)
            for outer,inner in ((j,k),(k,j)):
                m=f==inner
                val=bits(y[m],X[m][:,use]@t)
                tests[outer,inner,p]=equal(val,h[m])*len(set(h[m]))
    for j in range(5):
        i=f!=j
        use=np.any(X[i]!=0,axis=0)
        ev=np.stack([sum(tests[j,k,p] for k in range(5) if k!=j) for p in PEN])/len(set(h[i]))
        sel=np.array(PEN)[len(PEN)-1-np.argmin(ev[::-1],axis=0)]
        choices.append(dict(penalty=sel.tolist(),loss=ev.tolist()))
        for p in PEN:
            cols=sel==p
            if not np.any(cols):continue
            t,g=fit(np.ascontiguousarray(X[i][:,use]),y[i][:,cols],p)
            z[np.ix_(~i,cols)]=X[~i][:,use]@t
            worst=max(worst,g)
    need(np.isfinite(z).all())
    return z,choices,worst

def most(inputs):
    second=Counter(t[-1] for x,u,v in inputs if u[-1]!=v[-1] for t in (u,v))
    return min(second,key=lambda t:(-second[t],t))
def law(inputs,arm):
    common=most(inputs)
    base=np.array([2*(u[4]-v[4])*((a=='y')-(b=='y')) for (a,b),u,v in inputs])
    added=np.array([3*((a=='y')-(b=='y'))*((u[-1]==common)-(v[-1]==common)) for (a,b),u,v in inputs])
    signal=base+added
    p=sigmoid(signal)
    return [np.zeros(len(base)),base,signal][arm],added!=0,(
        p*(bits(1,base)-bits(1,signal))+(1-p)*(bits(0,base)-bits(0,signal)))

def stats(y,zz,h):
    b,e=(bits(y,z) for z in zz)
    base,extra=equal(b,h),equal(e,h)
    gain=base-extra
    per=np.array([(b[h==q]-e[h==q]).mean(0) for q in sorted(set(h))])
    drop=(per.sum(0)-per.max(0))/(len(per)-1)
    return dict(base=base.tolist(),extra=extra.tolist(),gain=gain.tolist(),min_drop=drop.tolist(),
            passes=((gain>=.01)&(extra<1)&(drop>0)).tolist())

def run(inputs,f,h,y):
    val=[fitted(X,y,f,h) for X in matrices(inputs)]
    zz=[t[0] for t in val]
    return dict(logits=[z.tolist() for z in zz],labels=y.astype(int).tolist(),fits=[r[1] for r in val],
        gradient=[r[2] for r in val],summary=stats(y,zz,h))
