"""Certified bounds on paired-leaf retrieval over admissible vocabulary bijections."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import combinations
from math import comb
import numpy as np
from scipy.optimize import linear_sum_assignment
from src.statistics import leaf_pairing as parent

MODES=("BOTH","SHAPE","FREQUENCY")


def partition(words,R,V,mode):
    groups=defaultdict(list)
    for i,w in enumerate(words):
        shape=(len(w),w[0],w[-1])
        freq=(int(R[i].sum()),int(V[i].sum()))
        key=(shape if mode!="FREQUENCY" else (),freq if mode!="SHAPE" else ())
        groups[key].append(i)
    return [np.array(b,dtype=int) for _,b in sorted(groups.items())]


def number_orders(seq,cap):
    n=0
    ways=1
    for cnt in Counter(seq).values():
        ways*=comb(n+cnt,cnt)
        n+=cnt
        if ways>cap:return cap+1
    return ways


def orders(seq):
    seq=sorted(seq)
    while True:
        yield seq
        i=len(seq)-2
        while i>=0 and seq[i]>=seq[i+1]:i-=1
        if i<0:return
        j=len(seq)-1
        while seq[j]<=seq[i]:j-=1
        seq[i],seq[j]=seq[j],seq[i]
        seq[i+1:]=reversed(seq[i+1:])


def columns(a,b):
    return (int(np.dot(a&1,b&1)),int(np.dot(a>>1,b>>1)),int(np.dot(a&1,b>>1)),int(np.dot(a>>1,b&1)))


def reachable(r,v,classes):
    # Censor this optional tightening only. All analytic and constructive bounds survive.
    fixed=np.zeros(4,dtype=int)
    variable=[]
    for idx in classes:
        a,b=r[idx],v[idx]
        if np.all(a==a[0]) or np.all(b==b[0]):
            fixed+=columns(a,b)
            continue
        nr,nv=number_orders(a,384),number_orders(b,384)
        if min(nr,nv)>384:return None
        if nr<nv:options={columns(np.array(x),b) for x in orders(a)}
        else:options={columns(a,np.array(x)) for x in orders(b)}
        if len(options)==1:fixed+=next(iter(options))
        else:variable.append(options)
    states={tuple(map(int,fixed))}
    for choices in sorted(variable,key=len):
        if len(states)*len(choices)>32768:return None
        states={tuple(x+y for x,y in zip(s,c)) for s in states for c in choices}
        if len(states)>4096:return None
    return states


def sign2(value):
    return 1+int(value>0)-int(value<0)


def margin(t,den):
    return sum((sgn*F(k,n-k) for k,n,sgn in zip(t,den,(1,1,-1,-1))),F())


def score_floor(den,bands,raw_min):
    shapes=[]
    slopes={F(0)}
    for n,(lo,hi) in zip(den,bands):
        vals=[F(k,n-k) for k in range(lo,hi+1)]
        shapes.append((lo,vals))
        for t in {lo,hi,(lo+hi)//2}:
            slopes.add(F(n,(n-t)**2))
    best=None
    for slope in slopes:
        val=slope*raw_min
        for i,(lo,ys) in enumerate(shapes):
            # Add a lower bound on J(t)-s*t for diagonals, and on its
            # negative for off-diagonals. The common linear part uses the
            # sharp rearrangement bound on t11+t22-t12-t21.
            val+=min((y-slope*(lo+n)) if i<2 else (slope*(lo+n)-y) for n,y in enumerate(ys))
        best=val if best is None else max(best,val)
    return best


def pair(R,V,classes,i,j,audit):
    r=R[:,i]+2*R[:,j]
    v=V[:,i]+2*V[:,j]
    rd=(r&1)-(r>>1)
    vd=(v&1)-(v>>1)
    lo=np.zeros(4,dtype=int)
    hi=lo.copy()
    lowmap=np.arange(len(r))
    highmap=lowmap.copy()
    for idx in classes:
        ra=r[idx];va=v[idx]
        nr=np.array([np.count_nonzero(ra&1),np.count_nonzero(ra&2)])
        nv=np.array([np.count_nonzero(va&1),np.count_nonzero(va&2)])
        for n,(k,l) in enumerate(((0,0),(1,1),(0,1),(1,0))):
            lo[n]+=max(0,nr[k]+nv[l]-len(idx))
            hi[n]+=min(nr[k],nv[l])
        order=idx[np.argsort(rd[idx],kind="stable")]
        back=idx[np.argsort(vd[idx],kind="stable")]
        lowmap[order]=back[::-1]
        highmap[order]=back
    raw=[int(rd@vd[lowmap]),int(rd@vd[highmap])]
    if audit:
        # Layer decomposition of {-1,0,1} scores using exact set-intersection bounds.
        ends=[0,0]
        for b in classes:
            ra,va=rd[b]+1,vd[b]+1
            shift=int(ra.sum()+va.sum()-len(b))
            for z in range(2):
                add=0
                for k in (1,2):
                    for l in (1,2):
                        n,m=int(sum(ra>=k)),int(sum(va>=l))
                        add+=max(0,n+m-len(b)) if z==0 else min(n,m)
                ends[z]+=add-shift
        assert ends==raw
    rr=R.sum(axis=0);vv=V.sum(axis=0)
    den=[int(rr[i]+vv[i]),int(rr[j]+vv[j]),int(rr[i]+vv[j]),int(rr[j]+vv[i])]
    bands=list(zip(map(int,lo),map(int,hi)))
    lower=score_floor(den,bands,raw[0])
    upper=-score_floor(den[2:]+den[:2],bands[2:]+bands[:2],-raw[1])
    assert lower<=upper
    attained=reachable(r,v,classes)
    nstates=None
    if attained is not None:
        deltas=[margin(t,den) for t in attained]
        assert lower<=min(deltas)<=max(deltas)<=upper
        assert [min(t[0]+t[1]-t[2]-t[3] for t in attained),max(t[0]+t[1]-t[2]-t[3] for t in attained)]==raw
        lower,upper=min(deltas),max(deltas)
        nstates=len(attained)
    return dict(lower=str(lower),upper=str(upper),raw_range=raw,states=nstates,half_score=[sign2(lower),sign2(upper)]),lowmap


def analyze(leaves,names,mode,audit=False):
    rectos=[leaves[g][1] for g in names]
    versos=[leaves[g][2] for g in names]
    words=sorted(set.union(*rectos,*versos))
    R,V=parent.incidence(rectos,words),parent.incidence(versos,words)
    classes=partition(words,R,V,mode)
    n=len(names)
    pairs=np.array(list(combinations(range(n),2)),dtype=int)
    m=len(words)
    identity=np.arange(m)
    linear=identity.copy()
    # Feasible global challenger. The scientific lower bound never relies on optimality of this call.
    for idx in classes:
        X,Y=R[idx],V[idx]
        cost=n*(X@Y.T)-np.outer(X.sum(axis=1),Y.sum(axis=1))
        rows,cols=linear_sum_assignment(cost)
        linear[idx[rows]]=idx[cols]
    lower=[]
    mappings=[("identity",identity),("all_raw",linear)]
    for i,j in pairs:
        info,trial=pair(R,V,classes,i,j,audit)
        lower.append(dict(leaves=[names[i],names[j]],**info))
        mappings.append((names[i]+"/"+names[j],trial))
    best_score=None
    for key,rename in mappings:
        assert all(set(rename[b])==set(b) for b in classes)
        matrix=R.T@V[rename]
        scores=parent.exact_margins(matrix,R.sum(axis=0),V.sum(axis=0),pairs,np.arange(n))
        assert all(e["half_score"][0]<=x<=e["half_score"][1] for x,e in zip(scores,lower))
        if best_score is None or scores.sum()<best_score:
            best_score=int(scores.sum())
            best=(key,rename.tolist(),scores.tolist())
    return dict(names=names,mode=mode,types=m,classes=len(classes),pairs=lower,
                map_origin=best[0],map_to_verso_indices=best[1],witness_scores=best[2])


def assess(summaries):
    rows=[(r["leaves"],r["half_score"][0],v,r["half_score"][1],r["states"] is not None,r["raw_range"][0])
          for s in summaries for r,v in zip(s["pairs"],s["witness_scores"])]
    if not rows:return dict(status="INSUFFICIENT_SUPPORT")
    groups=sorted({g for ns,*_ in rows for g in ns})
    def bounds(sample):
        return [F(sum(r[i] for r in sample),2*len(sample)) for i in (1,2)]
    low,high=bounds(rows)
    cases=[(low,high)]+[bounds([r for r in rows if g not in r[0]]) for g in groups if any(g not in r[0] for r in rows)]
    if len(groups)<8 or len(summaries)<3 or len(rows)<6:status="INSUFFICIENT_SUPPORT"
    elif min(x[0] for x in cases)>F(1,2):status="MAJORITY_FORCED"
    elif high<=F(1,2):status="ERASURE_CONSTRUCTED"
    else:status="CAPACITY_OPEN"
    return dict(status=status,pairs=len(rows),groups=len(groups),strata=len(summaries),lower=str(low),witness=str(high),
                omission_lower_min=str(min(c[0] for c in cases)),forced_wins=sum(r[1]==2 for r in rows),
                forced_losses=sum(r[3]==0 for r in rows),exact_signs=sum(r[1]==r[3] for r in rows),
                fully_enumerated=sum(r[4] for r in rows),positive_minimum_raw_margin=sum(r[5]>0 for r in rows))
