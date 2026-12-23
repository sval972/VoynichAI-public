"""Unfitted recto/verso matching, preserving observed transcription identities."""
from collections import Counter,defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import comb
import re
import numpy as np
from src.statistics.triple_rank_substitutions import VIEWS,MASKED

SOURCE={"ZL_EVA":"ZL","IT_EVA":"IT","FG_FSG":"FG"}
HASH={"ZL":"bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
      "IT":"7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
      "FG":"a1460a05ff610a406e62b4095a8f8e88c04653c1ef4aa5ad6428ddb1ac01fe06"}


def select(ledger,profile,split,metadata,owned=False):
    assert profile["source_role"]=="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE" and not profile["protected_access"]
    signatures=defaultdict(set)
    identifiers=set()
    for r in metadata:
        src=r["source"]
        g,p=r["folio_group"],r["page"]
        assert r["split"]=="train" and split[g]["split"]=="train" and p in split[g]["pages"]
        if src in HASH:
            assert owned or r["source_sha256"]==HASH[src]
            signatures[src,p].add(tuple((r["states"][f],r["codes"][f]) for f in ("H","L","I")))
            identifiers.add((src,g,p,r["locus_id"]))
    raw={v:[] for v in VIEWS}
    for v in VIEWS[:2]:
        raw[v]=[(r["group"],r["page"],r["locus"],r) for r in profile["views"][v]["frames"]]
    raw["FG_FSG"]=[(r["group"],*r["key"],r) for r in ledger if r["disposition"]=="ACCEPT"]
    selected={}
    log={}
    for v,rows in raw.items():
        faces=defaultdict(list)
        seen=set()
        drops=Counter()
        for g,p,k,r in rows:
            assert (p,k) not in seen
            seen.add((p,k))
            assert split[g]["split"]=="train" and p in split[g]["pages"] and (SOURCE[v],g,p,k) in identifiers
            match=re.fullmatch(r"(f[1-9][0-9]*)([rv])",p)
            if (p,k)==MASKED:
                drops["masked"]+=1
            elif match is None or g!=match[1]:
                drops["non_simple_face_or_group"]+=1
            else:
                words=r["words"] if v=="FG_FSG" else r["text"].split(" ")
                assert all(isinstance(w,str) and w for w in words)
                faces[g,p[-1]].append(words)
        leaves={}
        details=[]
        for g in sorted({g for g,side in faces}):
            sigs=[]
            counts=[]
            for side in ("r","v"):
                sig=signatures[SOURCE[v],g+side]
                rows_=faces.get((g,side),[])
                counts.append([len(rows_),sum(map(len,rows_))])
                if len(sig)==1:
                    h,l,i=next(iter(sig))
                    if h[0]=="known" and i[0]=="known" and l[0] in ("known","missing"):
                        sigs.append((h,l,i))
            if not all(n>=2 and w>=12 for n,w in counts):
                reason="TOO_FEW_ROWS_OR_WORDS"
            elif len(sigs)!=2:
                reason="AMBIGUOUS_OR_UNSUPPORTED_METADATA"
            else:
                reason="ELIGIBLE"
                leaves[g]=(tuple(sigs),*[set(w for line in faces[g,side] for w in line) for side in ("r","v")])
            details.append([g,reason,counts,sigs])
        selected[v]=leaves
        log[v]=dict(records=len(rows),drops=dict(drops),leaf_decisions=details)
    return selected,log


def blocks(leaves,local=True):
    strata=defaultdict(list)
    for g,(signature,_,_) in leaves.items():
        band=(int(g[1:])-1)//8 if local else None
        strata[signature,band].append(g)
    return [sorted(group,key=lambda g:int(g[1:])) for group in strata.values() if len(group)>1]


def incidence(sets,words):
    return np.array([[int(w in s) for s in sets] for w in words],dtype=np.int64)


def margins(intersect,rsize,vsize,pairs,perm):
    # Compare two rational Jaccard sums using exact scaled integer signs.
    # Use int64 only if the integer range was checked on entry.
    i,j=pairs.T
    k,l=perm[i],perm[j]
    a,b,c,d=intersect[i,k],intersect[j,l],intersect[i,l],intersect[j,k]
    u=rsize[i]+vsize[k]-a
    v=rsize[j]+vsize[l]-b
    x=rsize[i]+vsize[l]-c
    y=rsize[j]+vsize[k]-d
    diff=(a*v+b*u)*x*y-(c*y+d*x)*u*v
    return (1+np.sign(diff)).astype(np.int64)


def exact_margins(intersect,rsize,vsize,pairs,perm):
    def similarity(i,j):
        n=int(intersect[i,j])
        return Fraction(n,int(rsize[i])+int(vsize[j])-n)
    results=[]
    for i,j in pairs:
        k,l=perm[i],perm[j]
        delta=similarity(i,k)+similarity(j,l)-similarity(i,l)-similarity(j,k)
        results.append(1+int(delta>0)-int(delta<0))
    return np.array(results,dtype=np.int64)


def stratum(leaves,names,seed,audit,draws=999):
    rsets=[leaves[g][1] for g in names]
    vsets=[leaves[g][2] for g in names]
    words=sorted(set.union(*rsets,*vsets))
    R,V=incidence(rsets,words),incidence(vsets,words)
    if audit:
        base=np.array([[len(r&v) for v in vsets] for r in rsets],dtype=np.int64)
        assert np.array_equal(base,R.T@V)
    else:base=R.T@V
    sizes=(R.sum(axis=0),V.sum(axis=0))
    assert max(map(len,rsets))+max(map(len,vsets)) < 30000
    # Each product term is bounded by 2 times max_union^4 (< 2^63).
    ids=np.arange(len(names))
    pairs=np.array(list(combinations(ids,2)),dtype=int)
    fn=exact_margins if audit else margins
    observed=fn(base,*sizes,pairs,ids)
    shape=lambda w:(len(w),w[0],w[-1])
    rs=[set(map(shape,s)) for s in rsets]
    vs=[set(map(shape,s)) for s in vsets]
    bx=np.array([[len(r&v) for v in vs] for r in rs],dtype=np.int64)
    boundary=fn(bx,np.array(list(map(len,rs))),np.array(list(map(len,vs))),pairs,ids)
    buckets=defaultdict(list)
    for idx,w in enumerate(words):
        buckets[shape(w),int(R[idx].sum()),int(V[idx].sum())].append(idx)
    active=[np.array(indices) for _,indices in sorted(buckets.items())
            if len(indices)>1 and any(R[i].any() and V[i].any() for i in indices)]
    keep=np.arange(len(words))
    rng=np.random.default_rng(int.from_bytes(sha256(seed.encode()).digest()[:8],"big"))
    nulls=[[],[]]
    for d in range(draws):
        perm=rng.permutation(ids)
        # Both phases replay the same randomizations. The audit directly checks
        # rational signs on native and the first five randomizations in each stratum.
        verify=exact_margins if audit and d<5 else margins
        nulls[0].append(int(verify(base,*sizes,pairs,perm).sum()))
        for b in active:
            keep[b]=rng.permutation(b)
        new=R.T@V[keep]
        nulls[1].append(int(verify(new,*sizes,pairs,ids).sum()))
    return dict(groups=names,pairs=[[names[i],names[j],int(x),int(y)] for (i,j),x,y in zip(pairs,observed,boundary)],
                face_draws=nulls[0],rename_draws=nulls[1],types=len(words),eligible_rename_types=sum(map(len,active)))


def assess(strata):
    pairs=[p for s in strata for p in s["pairs"]]
    groups=sorted({g for p in pairs for g in p[:2]})
    if not pairs:
        return dict(status="INSUFFICIENT_SUPPORT",comparisons=0,groups=0,strata=0)
    score=sum(r[2] for r in pairs)
    denom=2*len(pairs)
    def value(rows):
        return sum(r[2] for r in rows)/(2*len(rows))
    omissions=[value([r for r in pairs if g not in r[:2]]) for g in groups if any(g not in r[:2] for r in pairs)]
    tails={}
    ranges={}
    for k in ("face_draws","rename_draws"):
        draws=np.sum([s[k] for s in strata],axis=0)
        tails[k]=(1+int(np.sum(draws>=score)))/(len(draws)+1)
        ranges[k]=[float(draws.min()/denom),float(draws.max()/denom)]
    supported=len(groups)>=8 and len(strata)>=3 and len(pairs)>=6
    consistent=min([score/denom,*omissions])>.5 and score/denom>=.60
    if not supported:status="INSUFFICIENT_SUPPORT"
    elif consistent and all(p<=.05 for p in tails.values()):status="LEAF_WORD_IDENTITY_SUPPORTED"
    elif consistent and tails["face_draws"]<=.05:status="FACE_MATCH_ONLY"
    else:status="LEAF_MATCH_UNRESOLVED"
    return dict(status=status,groups=len(groups),strata=len(strata),comparisons=len(pairs),
                wins=sum(r[2]==2 for r in pairs),ties=sum(r[2]==1 for r in pairs),
                losses=sum(r[2]==0 for r in pairs),score=score/denom,boundary_score=sum(p[3] for p in pairs)/denom,
                deletion_range=[min([score/denom,*omissions]),max([score/denom,*omissions])],
                tails=tails,null_ranges=ranges)
