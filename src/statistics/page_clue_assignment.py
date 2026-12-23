"""Test recognizable physical line identities from paired or disjoint page samples."""
from collections import defaultdict
from itertools import combinations
import numpy as np
from src.statistics.disjoint_page_codes import halves,stable
from src.statistics.paired_passage_clues import vectors


def fold(books,folds,view,held,audit,seed):
    source,target=books["FG_FSG"],books[view]
    common=sorted(source.keys() & target.keys())
    split=halves([k for k in common if folds[k[0]]!=held],source)
    pages=[]
    used=set()
    for page in sorted(split,key=lambda p:(stable(p),p)):
        if page[0] not in used:
            pages.append(page)
            used.add(page[0])
        if len(pages)==12:break
    if len(pages)<12:
        return dict(pages=pages,supported=False,panels={})
    bins=defaultdict(list)
    queries=[k for k in common if folds[k[0]]==held]
    for i,k in enumerate(queries):
        bins[k[:2],len(source[k]),len(target[k])].append(i)
    pairs=[(p[0],i,j) for (p,_,_),ix in sorted(bins.items()) for i,j in combinations(ix,2)]
    result=dict(pages=pages,supported=True,halves=[split[p] for p in pages],panels={})
    for h in range(2):
        for tag in ("same","disjoint"):
            result["panels"][f"{h}_{tag}"]={}
    if not pairs:return result
    groups=sorted({g for g,i,j in pairs})
    gi=np.array([groups.index(g) for g,i,j in pairs])
    counts=np.bincount(gi)
    ix,jx=np.array([(i,j) for g,i,j in pairs]).T
    def bag(book,p,h):
        return [w for k in split[p][h] for w in book[k]]
    for h in range(2):
        anchors=[bag(target,p,h) for p in pages]
        v=vectors(anchors,[target[k] for k in queries])
        right=v[ix]-v[jx]
        blocks=np.array(sorted(range(12),key=lambda k:(len(anchors[k]),k))).reshape(-1,4)
        rng=np.random.default_rng(seed+10000*h)
        perms=[np.arange(12)]
        for _ in range(255):
            perm=np.arange(12)
            perm[blocks]=rng.permuted(blocks,axis=1)
            perms.append(perm)
        for tag,src_h in (("same",h),("disjoint",1-h)):
            src_anchors=[bag(source,p,src_h) for p in pages]
            v=vectors(src_anchors,[source[k] for k in queries])
            left=v[ix]-v[jx]
            assert 288*int(abs(left).max())*int(abs(right).max()) < 2**62
            correction=left.sum(axis=1)*right.sum(axis=1)
            scores=[]
            for t,perm in enumerate(perms):
                diff=12*(left*right[:,perm]).sum(axis=1)-correction
                if audit and t==0:
                    for index,(aa,bb) in enumerate(zip(left.tolist(),right.tolist())):
                        assert diff[index]==sum(x*(12*y-sum(bb)) for x,y in zip(aa,bb))
                scores.append(np.bincount(gi,weights=1+np.sign(diff),minlength=len(groups)).astype(int))
            panel=result["panels"][f"{h}_{tag}"]
            for i,g in enumerate(groups):
                panel[g]=dict(pairs=int(counts[i]),twice_correct=[int(x[i]) for x in scores])
    return result


def summarize(fold_rows):
    totals={}
    means={}
    def minimum(obs):
        return min(float(obs.mean()),float(((obs.sum()-obs)/(len(obs)-1)).min())) if len(obs)>1 else float(obs.mean())
    for h in range(2):
        for tag in ("same","disjoint"):
            key=f"{h}_{tag}"
            merged={}
            for r in fold_rows:
                cells=r["panels"].get(key,{})
                assert not set(merged)&set(cells)
                merged.update(cells)
            if not merged:
                totals[key]=dict(groups=0,pairs=0,passes=False)
                continue
            ns=np.array([merged[g]["pairs"] for g in sorted(merged)])
            xs=np.array([merged[g]["twice_correct"] for g in sorted(merged)])/(2*ns[:,None])
            means[key]=xs[:,0]
            low=minimum(xs[:,0])
            obs,*refs=xs.mean(axis=0).tolist()
            ref=float(np.mean(refs))
            p=(1+sum(v>=obs-1e-12 for v in refs))/256
            support=all(r["supported"] for r in fold_rows) and len(ns)>=12 and int(ns.sum())>=100
            totals[key]=dict(groups=len(ns),pairs=int(ns.sum()),accuracy=obs,omit_min=low,
                             null_mean=ref,gain=obs-ref,upper_p=p,support=support,
                             passes=bool(support and low>.6 and obs-ref>.05 and p<=.025))
        if f"{h}_same" in means:
            delta=means[f"{h}_same"]-means[f"{h}_disjoint"]
            totals[f"{h}_difference"]=dict(mean=float(delta.mean()),minimum=minimum(delta),
                passes=bool(totals[f"{h}_same"]["support"] and minimum(delta)>.05))
    return totals
