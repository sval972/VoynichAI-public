"""Endpoint-only paired segmentation. No file access or source labels."""
from collections import defaultdict
from math import isfinite
import numpy as np

STEPS=((1,1),(1,2),(2,1))


def feasible(a,b):
    return a<=2*b and b<=2*a


def arcs(pair):
    a,b=pair
    n,m=len(a),len(b)
    for i in range(n):
        for j in range((i+1)//2,min(m,2*i+1)):
            if not feasible(n-i,m-j):
                continue
            for p,q in STEPS:
                r,s=i+p,j+q
                if r<=n and s<=m and feasible(n-r,m-s):
                    yield (i,j),(r,s),(a[i:r],b[j:s])


def infer(pair,book):
    """Return exact number of full paths and cuts shared by all of them."""
    origin=(0,0)
    end=tuple(map(len,pair))
    out=defaultdict(int,{origin:1})
    edges=[]
    for u,v,t in arcs(pair):
        if t in book and out.get(u):
            out[v]+=out[u]
            edges.append((u,v))
    total=out.get(end,0)
    if not total:
        return 0,frozenset()
    back=defaultdict(int,{end:1})
    for u,v in reversed(edges):
        back[u]+=back[v]
    assert back[origin]==total
    return total,frozenset(u for u in out if u not in (origin,end) and out[u]*back[u]==total)


def verify(pair,book):
    """Independent reverse DP: obligatory nodes are suffix intersections."""
    a,b=pair
    v=(len(a),len(b))
    table={v:(1,frozenset())}
    for i in reversed(range(len(a))):
        for j in reversed(range(len(b))):
            options=[]
            for p,q in ((1,2),(2,1),(1,1)):
                r,s=i+p,j+q
                if (r,s) in table and (a[i:r],b[j:s]) in book:
                    count,rest=table[r,s]
                    options.append((count,rest|{(r,s)}))
            if options:
                table[i,j]=(sum(c for c,S in options),frozenset.intersection(*(S for c,S in options)))
    n,S=table.get((0,0),(0,frozenset()))
    return n,S-{v}


def isolated(pairs):
    return {p for p in pairs if tuple(map(len,p)) in STEPS}


def fit(pairs,rounds=20,guard=lambda:None,trace=False):
    """Unit weights conditional on endpoints. Last E counts capped per training type for pruning."""
    V=tuple(dict.fromkeys(pairs))
    assert V
    # Each layer is indexed by source left offset. No edge stays in a layer.
    layers=defaultdict(list)
    unit_id={}
    grouped=[]
    edge_count=0
    starts=[]
    ends=[]
    nodes=0
    for z,pair in enumerate(V):
        if z%128==0:
            guard()
        assert feasible(*map(len,pair))
        idx={}
        occurrences={}
        for u,v,t in arcs(pair):
            it=unit_id.setdefault(t,len(unit_id))
            if it not in occurrences:
                occurrences[it]=len(grouped)
                grouped.append(it)
            i=idx.setdefault(u,nodes+len(idx))
            j=idx.setdefault(v,nodes+len(idx))
            layers[u[0]].append((i,j,it,occurrences[it]))
            edge_count+=1
            if edge_count>1500000:
                raise RuntimeError('edge cap')
        starts.append(idx[0,0])
        ends.append(idx[tuple(map(len,pair))])
        nodes+=len(idx)
    assert len(unit_id)<=150000 and len(V)<=8000
    G=len(grouped)
    ids=np.asarray(grouped,dtype=np.int32)
    del grouped
    layers=[np.array(layers[i],dtype=np.int32).T.copy() for i in sorted(layers)]
    starts=np.asarray(starts,dtype=np.int32)
    ends=np.asarray(ends,dtype=np.int32)
    # Nodes of a given example are consecutive.
    owners=np.repeat(np.arange(len(V)),np.diff(np.r_[starts,nodes]))
    assert len(owners)==nodes and starts[0]==0
    U=len(unit_id)
    logw=np.full(U,-np.log(U))
    history=[]
    for h in range(rounds):
        guard()
        a=np.full(nodes,-np.inf)
        b=a.copy()
        a[starts]=0
        b[ends]=0
        for i,j,t,g in layers:
            np.logaddexp.at(a,j,a[i]+logw[t])
        Z=a[ends]
        assert np.all(np.isfinite(Z))
        uses=np.zeros(G)
        for i,j,t,g in reversed(layers):
            val=logw[t]+b[j]
            np.logaddexp.at(b,i,val)
            np.add.at(uses,g,np.exp(np.minimum(0.,a[i]+val-Z[owners[i]])))
        assert np.allclose(Z,b[starts],atol=1e-9,rtol=1e-12)
        counts=np.bincount(ids,weights=uses,minlength=U)
        assert np.all(np.isfinite(counts)) and counts.sum()>0
        if trace:
            history.append(dict(zip(unit_id,counts)))
        # Underflow to zero has no practical weight, floor only to keep logs finite.
        logw=np.log(np.maximum(counts,np.finfo(float).tiny))-np.log(counts.sum())
    support=np.bincount(ids,weights=np.minimum(1.,uses),minlength=U)
    keep=support>=2.
    norm=counts[keep].sum()
    book={t:float(counts[i]/norm) for t,i in unit_id.items() if keep[i]}
    assert all(isfinite(w) and w>0 for w in book.values())
    assert not book or abs(sum(book.values())-1)<1e-9
    return book,dict(candidates=U,edges=edge_count,retained=len(book),near=int(np.sum(np.abs(support-2)<1e-10))),history


def one_side(w,images,greedy=False):
    """All possible boundaries, ignoring underlying unit identities."""
    best={len(w):(0,1,frozenset())}
    for i in reversed(range(len(w))):
        opts=[]
        for j in (i+1,i+2):
            if j in best and w[i:j] in images:
                cost,n,cuts=best[j]
                opts.append((j-i if greedy else cost+1,n,cuts|{j}))
        if opts:
            key=min(x[0] for x in opts)
            equal=[x for x in opts if x[0]==key]
            best[i]=(key,sum(x[1] for x in equal),equal[0][2])
    if not 0 in best:
        return 0,frozenset()
    _,count,S=best[0]
    return count,S-{len(w)} if count==1 else frozenset()
