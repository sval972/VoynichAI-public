"""No input adapter. Ordered leaves with side layout and invented vocabulary."""
import os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[key]='1'
import numpy as np
from collections import Counter

def shape(x):
    return x[0],x[-1],min(len(x),8)

def arrays(rows):
    counts=[Counter(v) for r in rows for v in r['sides']]
    assert all(counts)
    def matrix(cs):
        keys=sorted(set().union(*cs))
        return np.array([[c.get(k,0) for k in keys] for c in cs],float)
    freq=matrix(counts)
    edge=matrix([Counter(map(shape,v)) for r in rows for v in r['sides']])
    hist=edge/edge.sum(1,keepdims=True)
    cats=matrix([{(k,r[k]):1 for k in ('hand','quire','variety','split')} for r in rows])
    meta=np.array([[r['leaf'],*r['layout']] for r in rows],float)
    return cats,meta,hist[::2]-hist[1::2],freq

def predict(data,sheets,y,i,j):
    # Union storage only. Delete every coordinate absent from training before use.
    cat,num,hist,freq=data
    h=sheets[i]
    w=1/(h[:,None]==h).sum(axis=1)
    p=w/w.sum()
    mu=p@y[i]
    a=np.r_[i,j]
    m=len(i)
    def block(z):
        if not z.size:return np.zeros((len(a),m))
        d=z-p@z[:m]
        if not np.any(np.ptp(z[:m],axis=0)):return np.zeros((len(a),m))
        g=d@d[:m].T
        return g/(p@np.diag(g))
    keep=np.ptp(num[i],axis=0)>0
    z=num[a][:,keep]
    z=z-p@z[:m]
    z/=np.sqrt(p@(z[:m]**2))
    metadata=block(np.c_[cat[a][:,cat[i].any(0)],z])
    shape_block=block(hist[a][:,hist[i].any(0)])
    u=freq.reshape(len(sheets),2,-1)
    v=u[a][:,:,u[i].any((0,1))]
    spell=np.sqrt(v/np.maximum(1,v.sum(2,keepdims=True)))
    extra=block(spell[:,0]-spell[:,1])
    def fit(k):
        alpha=np.linalg.solve(k[:m]+np.diag(1/w),y[i]-mu)
        return mu+k[m:]@alpha
    base=metadata+shape_block
    return np.column_stack([fit(base),fit(base+extra)])

def aggregate(rows,y,pred,skip=None):
    idx=[k for k,r in enumerate(rows) if r['sheet']!=skip]
    err=(pred[idx]-y[idx,None])**2
    h=np.array([rows[k]['sheet'] for k in idx])
    base,full=np.mean([err[h==s].mean(0) for s in sorted(set(h))],0)
    assert np.isfinite([base,full]).all()
    return dict(base=float(base),full=float(full),reduction=float(1-full/base) if base else None)

def run(rows,y,check=None):
    data=arrays(rows)
    h=np.array([r['sheet'] for r in rows])
    q=np.array([r['quire'] for r in rows])
    def folds(key,skip=None):
        use=h!=skip if skip is not None else np.ones(len(rows),bool)
        z=np.full((len(rows),2),np.nan)
        for val in sorted(set(key[use])):
            i=np.flatnonzero(use&(key!=val))
            j=np.flatnonzero(use&(key==val))
            z[j]=predict(data,h,y,i,j)
            if check:check(rows,y,i,j,z[j])
        sc=aggregate(rows,y,z,skip)
        sc['pred']=z[use].tolist()
        tied=(np.abs(z[use])<=1e-12)|(y[use,None]==0)
        sc['ties']=tied.sum(0).tolist()
        sc['correct']=((z[use]*y[use,None]>0)&~tied).sum(0).tolist()
        return sc
    main=folds(h)
    quire=folds(q)
    omit={str(s):folds(h,s) for s in sorted(set(h))}
    ok=main['reduction'] is not None and main['reduction']>=.10 and all(
        v['reduction'] is not None and v['reduction']>0 for v in [quire,*omit.values()])
    return dict(main=main,quire=quire,omit=omit,hit=ok)
