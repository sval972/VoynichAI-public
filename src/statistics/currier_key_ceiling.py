"""Certified best alphabet renaming for positional sign distributions."""
from collections import Counter,defaultdict
from math import fsum,log2
import string
import numpy as np
from scipy.optimize import linear_sum_assignment
from src.statistics import leaf_pairing as parent

SCALE=1000000
PANELS=("ALL","SAME_SECTION")


def assignment(matrix):
    """Integer maximum and independently checkable dual upper bound."""
    n=len(matrix)
    i,perm=linear_sum_assignment(matrix,maximize=True)
    assert np.array_equal(i,np.arange(n))
    selected=matrix[i,perm]
    delta=matrix-selected[:,None]
    v=np.zeros(n,dtype=np.int64)
    for _ in range(n):
        new=np.maximum(v,(v[perm,None]+delta).max(axis=0))
        if np.array_equal(new,v):break
        v=new
    u=selected-v[perm]
    assert (u[:,None]+v>=matrix).all() and np.array_equal(u+v[perm],selected)
    score=int(selected.sum())
    assert int(u.sum()+v.sum())==score
    return dict(score=score,key=perm.tolist(),u=u.tolist(),v=v.tolist())


def projection(ledger,profile,split,metadata,owned):
    assert profile["source_role"]=="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE" and not profile["protected_access"]
    labels=defaultdict(set)
    ids=set()
    for r in metadata:
        s,g,p,k=r["source"],r["folio_group"],r["page"],r["locus_id"]
        assert r["split"]=="train" and split[g]["split"]=="train" and p in split[g]["pages"]
        if s in parent.HASH:
            assert owned or r["source_sha256"]==parent.HASH[s]
            ids.add((s,g,p,k))
            labels[s,p].add(tuple((r["states"][z],r["codes"][z]) for z in "LI"))
    result={}
    log={}
    for view in parent.VIEWS:
        alphabet=string.ascii_letters+string.digits if view=="FG_FSG" else string.ascii_lowercase
        idx={c:i for i,c in enumerate(alphabet)}
        if view=="FG_FSG":
            rows=((r["group"],*r["key"],r) for r in ledger if r["disposition"]=="ACCEPT")
        else:
            rows=((r["group"],r["page"],r["locus"],r) for r in profile["views"][view]["frames"])
        counts=Counter()
        groups={mode:defaultdict(dict) for mode in PANELS}
        seen=set()
        src=parent.SOURCE[view]
        for g,p,k,rec in rows:
            assert (src,g,p,k) in ids and (p,k) not in seen
            seen.add((p,k))
            if (p,k)==parent.MASKED:
                counts["masked"]+=1
                continue
            pair=labels[src,p]
            styles={l for l,i in pair}
            sections={i for l,i in pair}
            if len(styles)!=1 or next(iter(styles)) not in (("known","A"),("known","B")):
                counts["unknown_or_mixed_style"]+=1
                continue
            style=next(iter(styles))[1]
            section=next(iter(sections))[1] if len(sections)==1 and next(iter(sections))[0]=="known" else None
            words=rec["words"] if view=="FG_FSG" else rec["text"].split(" ")
            if not words or any(not w or set(w)-idx.keys() for w in words):
                counts["outside_alphabet_record"]+=1
                continue
            counts[style+"_records"]+=1
            for i,w in enumerate(words):
                for j,c in enumerate(w):
                    for mode in PANELS:
                        if mode=="SAME_SECTION" and section is None:continue
                        key=(style,section if mode=="SAME_SECTION" else "",len(w),j,i==len(words)-1)
                        table=groups[mode][g]
                        if key not in table:table[key]=np.zeros(len(alphabet),dtype=np.int64)
                        table[key][idx[c]]+=1
        result[view]=(alphabet,groups)
        log[view]=dict(parsed=len(seen),disposition=dict(counts),alphabet=alphabet)
    return result,log


def probability(counts,n,m,k):
    return (counts*(m/n)+8/k)/(m+8)


def solve(rows,alphabet,audit,checkpoint):
    k=len(alphabet)
    zero=np.zeros(k,dtype=np.int64)
    totals=defaultdict(lambda:zero.copy())
    docs=Counter()
    for table in rows.values():
        for key,vec in table.items():
            totals[key]+=vec
            docs[key]+=1
    cells=sorted({c[1:] for c in totals})
    outcomes={style:{} for style in "AB"}
    for group,held in sorted(rows.items()):
        local={}
        for style,other in (("A","B"),("B","A")):
            full=sum(int(v.sum()) for key,v in held.items() if key[0]==style)
            if not full:continue
            fit=np.zeros((k,k),dtype=np.int64)
            oracle=fit.copy()
            own=free=count=0
            for cell in cells:
                keys=[(z,*cell) for z in (style,other)]
                if any(docs[key]-int(key in held)<2 for key in keys):continue
                freq=[totals[key]-held.get(key,zero) for key in keys]
                sizes=[int(a.sum()) for a in freq]
                m=min(sizes)
                if m<20:continue
                logs=[]
                for a,n in zip(freq,sizes):
                    p=probability(a,n,m,k)
                    assert abs(p.sum()-1)<1e-12
                    q=np.rint(SCALE*np.log2(p)).astype(np.int64)
                    if audit:
                        independent=[round(SCALE*log2((m*int(x)*k+8*n)/(n*k*(m+8)))) for x in a]
                        assert q.tolist()==independent
                    logs.append(q)
                held_vec=held.get(keys[0],zero)
                count+=int(held_vec.sum())
                own+=int(held_vec@logs[0])
                free+=int(np.sort(held_vec)@np.sort(logs[1]))
                fit+=freq[0][:,None]*logs[1][None,:]
                oracle+=held_vec[:,None]*logs[1][None,:]
            if not count:
                local[style]=dict(full=full,count=0)
                outcomes[style][group]=local[style]
                continue
            learned=assignment(fit)
            best=assignment(oracle)
            identity=int(np.trace(oracle))
            learned_test=int(oracle[np.arange(k),learned["key"]].sum())
            assert free>=best["score"]>=max(learned_test,identity)
            if audit:
                # A second optimization direction and explicit integer dual proof.
                assert assignment(oracle.T)["score"]==best["score"]
            local[style]=dict(full=full,count=count,within=own,identity=identity,learned=learned_test,
                              oracle=best["score"],cell_oracle=free,query_certificate=best,fit_certificate=learned,
                              query_matrix=oracle.tolist(),fit_matrix=fit.tolist())
            outcomes[style][group]=local[style]
        checkpoint(group,local)
    return outcomes


def evaluate(rows,seed):
    data=[r for r in rows.values() if r["count"]]
    total=sum(r["full"] for r in rows.values())
    if len(data)<2:return dict(status="INSUFFICIENT_SUPPORT",groups=len(data),total=total)
    arr=np.array([[(r["within"]-r[m])/(r["count"]*SCALE) for m in ("identity","learned","oracle","cell_oracle")] for r in data])
    n=len(arr)
    mean=arr.mean(axis=0)
    omissions=(arr.sum(axis=0)-arr)/(n-1)
    low=np.minimum(mean,omissions.min(axis=0))
    high=np.maximum(mean,omissions.max(axis=0))
    boot=arr[np.random.default_rng(seed).integers(n,size=(2000,n))].mean(axis=1)
    ci=np.quantile(boot,[.025,.975],axis=0)
    usable=sum(r["count"] for r in data)
    if n<8 or usable<600:status="INSUFFICIENT_SUPPORT"
    elif low[2]>.050001 and ci[0,2]>.020001:
        status="ALL_LEAF_KEYS_SHORT"
        if low[3]>.050001 and ci[0,3]>.020001:status="EVEN_POSITION_KEYS_SHORT"
        elif high[3]<.019999 and ci[1,3]<.049999:status="CONSISTENCY_COST"
    elif high[1]<.019999 and ci[1,1]<.049999:status="FITTED_KEY_WITHIN_MARGIN"
    else:status="UNRESOLVED"
    return dict(status=status,groups=n,eligible_signs=usable,total_signs=total,loss=mean.tolist(),
                omission_low=low.tolist(),omission_high=high.tolist(),fixed_score_interval=ci.tolist())
