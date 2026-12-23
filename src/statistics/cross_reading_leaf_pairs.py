"""Recover physical leaf pairings across alphabets on disjoint geographic training bands."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
import re
import numpy as np
from src.statistics import leaf_pairing as leaves
from src.statistics import unanchored_reading_code as reading

PANELS = ("ALL","COLD")
METRICS = ("sign","shape_expected","nearest","above_shape","above_retrieval")
DRAWS = 1999


def band(group):
    return (int(group[1:])-1)//8 if re.fullmatch(r"f[1-9][0-9]*",group) else None


def face_rosters(books,metadata,split,view,owned):
    sig,ids = defaultdict(set),set()
    for r in metadata:
        src,g,p,k = (r[x] for x in ("source","folio_group","page","locus_id"))
        assert r["split"]==split[g]["split"]=="train" and p in split[g]["pages"]
        if src in leaves.HASH:
            assert owned or r["source_sha256"]==leaves.HASH[src]
            sig[src,p].add(tuple((r["states"][z],r["codes"][z]) for z in "HLI"))
            ids.add((src,g,p,k))
    sides = []
    for v,side in (("FG_FSG","r"),(view,"v")):
        grouped = defaultdict(list)
        for (g,p,k),words in books[v].items():
            src = leaves.SOURCE[v]
            assert (src,g,p,k) in ids
            if band(g) is not None and p==g+side:
                grouped[g].append(words)
        faces = {}
        for g,rows in grouped.items():
            signatures = sig[src,g+side]
            counts = Counter(w for ws in rows for w in ws)
            if len(signatures)!=1 or len(rows)<2 or counts.total()<12:
                continue
            h,l,i = next(iter(signatures))
            if h[0]==i[0]=="known" and l[0] in ("known","missing"):
                faces[g] = ((h,l,i),counts)
        sides.append(faces)
    strata = defaultdict(list)
    front,back = sides
    for g in sorted(front.keys()&back.keys()):
        strata[band(g),front[g][0],back[g][0]].append(g)
    return {key:gs for key,gs in sorted(strata.items()) if len(gs)>=2},front,back


def translator(books,view,number,audit):
    fg,eva = books["FG_FSG"],books[view]
    # Irregular named groups are excluded from fitting rather than assigned a band.
    def donor(g):
        return band(g) is not None and band(g)!=number
    stocks = [{w for (g,p,k),words in rows.items() if donor(g) for w in words} for rows in (fg,eva)]
    aligned = defaultdict(Counter)
    for key in sorted(fg.keys()&eva.keys()):
        if donor(key[0]) and len(fg[key])==len(eva[key]):
            for w,y in zip(fg[key],eva[key]):
                aligned[w][y]+=1
    assert aligned
    learner = reading.Translator(aligned,audit)
    return lru_cache(maxsize=None)(learner.predict),stocks


def distributions(names,front,back,predict,stocks,panel):
    result = {}
    for g in names:
        source = {w:n for w,n in front[g][1].items() if panel=="ALL" or w not in stocks[0]}
        target = {w:n for w,n in back[g][1].items() if panel=="ALL" or w not in stocks[1]}
        if panel=="COLD" and min(len(source),len(target))<3:
            continue
        coded,retrieved = Counter(),Counter()
        for w,n in source.items():
            _,near,sign,_ = predict(w)
            # Empty is an explicit unmappable category with zero possible EVA hits.
            coded[sign]+=n
            retrieved[near]+=n
        result[g] = (coded,retrieved,target)
    return result


def stratum(faces,seed,audit,draws=DRAWS):
    names=sorted(faces)
    words=sorted({w for rows in faces.values() for counts in rows for w in counts})
    arrays=[]
    for arm in range(3):
        matrix=np.array([[faces[g][arm].get(w,0) for w in words] for g in names],dtype=float)
        arrays.append(matrix/matrix.sum(axis=1,keepdims=True))
    r,near,v = arrays
    shape = defaultdict(list)
    for i,w in enumerate(words):
        # A retrieval-only word is outside the sign/target renaming universe.
        if r[:,i].any() or v[:,i].any():
            shape[(len(w),w[:1],w[-1:])].append(i)
    expected=np.zeros((len(names),len(names)))
    for ix in shape.values():
        expected += np.outer(r[:,ix].sum(axis=1),v[:,ix].sum(axis=1))/len(ix)
    exact,nearest = r@v.T,near@v.T
    if audit:
        for i,g in enumerate(names):
            for j,h in enumerate(names):
                src,ret,_ = faces[g]
                target=faces[h][2]
                for counts,matrix in ((src,exact),(ret,nearest)):
                    num=sum(n*target.get(w,0) for w,n in counts.items())
                    assert abs(matrix[i,j]-num/(sum(counts.values())*sum(target.values())))<1e-12
                val=sum(r[i,t]*v[j,ix].sum()/len(ix) for ix in shape.values() for t in ix if r[i,t])
                assert abs(val-expected[i,j])<1e-12
    pairs=np.array(list(combinations(range(len(names)),2)))
    a,b=pairs.T
    def margins(m,k,l):
        return .5*(m[a,k]+m[b,l]-m[a,l]-m[b,k])
    mats=np.array([exact,expected,nearest,exact-expected,exact-nearest])
    observed=np.column_stack([margins(m,a,b) for m in mats])
    rng=np.random.default_rng(int.from_bytes(sha256(seed.encode()).digest()[:8],"big"))
    null=np.empty((draws,len(METRICS)))
    renamed=np.empty(draws)
    indices=np.arange(len(words))
    active=[ix for ix in shape.values() if len(ix)>1 and np.any(r[:,ix]) and np.any(v[:,ix])]
    for d in range(draws):
        perm=rng.permutation(len(names))
        null[d]=[margins(m,perm[a],perm[b]).sum() for m in mats]
        for ix in active:
            indices[ix]=rng.permutation(ix)
        renamed[d]=margins(r[:,indices]@v.T-expected,a,b).sum()
    return dict(names=names,pairs=[[names[i],names[j],*s] for (i,j),s in zip(pairs,observed.tolist())],
                face_null=null.tolist(),rename_null=renamed.tolist(),sizes={g:[len(c) for c in cs] for g,cs in faces.items()})


def assess(strata):
    pairs=[r for part in strata for r in part["pairs"]]
    if not pairs:
        return dict(status="INSUFFICIENT",pairs=0)
    values=np.array([r[2:] for r in pairs])
    groups=sorted({g for r in pairs for g in r[:2]})
    omitted=[values[[g not in r[:2] for r in pairs]].mean(axis=0) for g in groups if any(g not in r[:2] for r in pairs)]
    effects=values.mean(axis=0)
    low=np.vstack([effects,*omitted]).min(axis=0)
    summed=values.sum(axis=0)
    null=np.sum([s["face_null"] for s in strata],axis=0)
    ren=np.sum([s["rename_null"] for s in strata],axis=0)
    tails=(1+(null>=summed-1e-12).sum(axis=0))/(1+len(null))
    rename_tail=(1+int((ren>=summed[3]-1e-12).sum()))/(1+len(ren))
    passes=(effects>.001)&(low>1e-12)&(tails<=.05)
    support=len(groups)>=8 and len(strata)>=3 and len(pairs)>=6
    status="INSUFFICIENT" if not support else "IDENTITY_TRANSFER" if passes[0] and passes[3] and rename_tail<=.05 else "PAIRING_ONLY" if passes[0] else "UNRESOLVED"
    return dict(status=status,pairs=len(pairs),groups=len(groups),strata=len(strata),mean=effects.tolist(),omit_low=low.tolist(),
                face_tails=tails.tolist(),rename_tail=rename_tail,positive_over_retrieval=bool(support and passes[4]),
                sign_choice_accuracy=float((np.sum(values[:,0]>1e-12)+.5*np.sum(np.abs(values[:,0])<=1e-12))/len(pairs)))
