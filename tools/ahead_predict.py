"""Forward interface. No addresses, other rows or grading flags in Features."""
import hashlib,math,sys
from collections import Counter
from pathlib import Path
from dataclasses import dataclass
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ahead_frame import shape
@dataclass(frozen=True)
class Features:
    fields:tuple
    words:tuple
def features(c,words):
    r=c.row
    assert len(words)==len(r.ids)>=2
    a=min(c.k,10)
    sec,var=(r.zone[2],r.zone[4]) if r.view!='R' else (None,None)
    return Features((a,(r.number-1)//5,c.hand,sec,var,r.zone[0],min(16,r.n),min(14,len(words)),(a,sec)),tuple(sorted(words)))
def entries(x):
    for i,v in enumerate(x.fields):
        yield (i,v),1.
    for k,n in sorted(Counter(map(shape,x.words)).items()):
        yield ('s',k),n/math.sqrt(len(x.words))
def sigmoid(a):
    return np.exp(-np.logaddexp(0.,-a))
def fit(xs,y):
    # Sparse Newton, Jacobi-preconditioned conjugate gradients.
    assert set(y)=={0,1} and len(y)==len(xs)
    names={}
    rr,cc,v=map(np.array,zip(*((i,names.setdefault(k,len(names)+1),t) for i,x in enumerate(xs)
                                for k,t in [((None,),1.),*entries(x)])))
    n=len(names)+1
    def mul(b):return np.bincount(rr,v*b[cc],len(xs))
    def tmul(b):return np.bincount(cc,v*b[rr],n)
    penalty=np.ones(n)
    penalty[0]=penalty[1]=0 # constant column 1, index 0 unused
    penalty[0]=1
    def loss(b):
        m=mul(b)
        return np.sum(np.logaddexp(0.,m)-y*m)+.5*sum(penalty*b*b)
    b=np.zeros(n)
    for step in range(50):
        p=sigmoid(mul(b))
        r=tmul(y-p)-penalty*b
        err=np.max(np.abs(r))
        if err<2e-7:
            return {k:float(b[j]) for k,j in names.items()},p,dict(iterations=step,gradient=float(err),objective=float(loss(b)))
        d=p*(1-p)
        inv=1/(np.bincount(cc,v*v*d[rr],n)+penalty)
        move=np.zeros(n)
        z=inv*r
        t=z.copy()
        for _ in range(300):
            h=tmul(d*mul(t))+penalty*t
            a=(r@z)/(t@h)
            move+=a*t
            old=r@z
            r-=a*h
            if np.max(abs(r))<max(1e-9,err*.0002):break
            z=inv*r
            t=z+(r@z)/old*t
        else: raise ArithmeticError("linear solve")
        step_size=1.
        start=loss(b)
        while loss(b+step_size*move)>start+1e-9:
            step_size/=2
            assert step_size>1e-8
        b+=step_size*move
    raise ArithmeticError("no convergence")
def rng(*tag):
    return np.random.default_rng(int.from_bytes(hashlib.sha256(repr(('E2425.v1',*tag)).encode()).digest(),'big'))
def corrections(xs,y,p,tag):
    n=np.array([len(x.words) for x in xs])
    a=1/np.sqrt(np.repeat(n,n))
    num=a*np.repeat(y-p,n)
    den=a*a*np.repeat(p*(1-p),n)
    tokens=[w for x in xs for w in x.words]
    vocab=sorted(set(tokens),key=lambda w:(shape(w),w))
    index={w:i for i,w in enumerate(vocab)}
    groups={}
    group=np.array([groups.setdefault(shape(w),len(groups)) for w in vocab])
    t=np.array([index[w] for w in tokens])
    freq=np.bincount(t)
    movable=np.bincount(group)[group[t]]>1
    total=np.bincount(group,weights=freq)
    order=np.argsort(group[t],kind='stable')
    scores=[]
    changed=[]
    for j in range(40):
        if j:
            ix=rng('disrupt',tag,j).permutation(len(t))
            z=np.empty_like(t)
            z[order]=t[ix[np.argsort(group[t[ix]],kind='stable')]]
            assert np.array_equal(group[z],group[t]) and np.array_equal(np.bincount(z),freq)
            changed.append(int(sum_np(z!=t)))
        else: z=t
        b=np.bincount(z,num)/(4+np.bincount(z,den))
        centered=b-(np.bincount(group,b*freq)/total)[group]
        centered[np.bincount(group)[group]==1]=0
        assert np.max(abs(np.bincount(group,centered*freq)))<1e-8
        scores.append(centered)
    return index,np.vstack(scores).T,dict(tokens=len(t),types=len(freq),single_shape=int(sum_np(np.bincount(group)==1)),
                      movable=int(sum_np(movable)),changed=changed)
sum_np=np.sum
def predict(x,coef,index,B):
    m=coef[(None,)]+math.fsum(coef.get(k,0.)*v for k,v in entries(x))
    ii=[index[w] for w in x.words if w in index]
    delta=np.sum(B[ii],axis=0)/math.sqrt(len(x.words))
    return sigmoid(m+np.r_[0.,np.clip(delta,-2,2)])
def fold(train,labels,held,tag,cached=None):
    # labels supplied for fitting only. Cache cannot match a changed shape design.
    y=np.array(labels,float)
    signature=hashlib.sha256(repr(([list(entries(x)) for x in train],labels)).encode()).digest()
    if cached is None:
        cached=(signature,fit(train,y))
    assert cached[0]==signature
    coef,p,info=cached[1]
    index,B,other=corrections(train,y,p,tag)
    result=[]
    seen=allwords=0
    for x in held:
        result.append(predict(x,coef,index,B))
        seen+=sum(w in index for w in x.words)
        allwords+=len(x.words)
    return result,dict(**info,**other,held=allwords,unseen=allwords-seen),cached
