"""Decision-theoretic sign-position games on full and identical physical lines."""
from collections import Counter,defaultdict
from itertools import combinations
import string
import numpy as np
from src.statistics import currier_key_ceiling as keys

parent = keys.parent
PANELS = ("ALL","SAME_SECTION","COMMON","COMMON_SECTION")


def projection(ledger,profile,split,metadata,owned):
    full,log = keys.projection(ledger,profile,split,metadata,owned)
    labels = defaultdict(set)
    for r in metadata:
        labels[r["source"],r["page"]].add((r["states"]["L"],r["codes"]["L"]))
    maps = []
    for view in parent.VIEWS:
        alphabet = set(string.ascii_letters+string.digits if view=="FG_FSG" else string.ascii_lowercase)
        if view=="FG_FSG":
            rows = ((r["group"],*r["key"],r["words"]) for r in ledger if r["disposition"]=="ACCEPT")
        else:
            rows = ((r["group"],r["page"],r["locus"],r["text"].split(" ")) for r in profile["views"][view]["frames"])
        ids = set()
        for group,page,locus,words in rows:
            if (page,locus)==parent.MASKED or not words or any(not w or set(w)-alphabet for w in words):
                continue
            label = labels[parent.SOURCE[view],page]
            if label in ({("known","A")},{("known","B")}):
                ids.add((group,page,locus,next(iter(label))[1]))
        maps.append(ids)
    shared = set.intersection(*maps)
    common = {r[:3] for r in shared}
    skim = [r for r in ledger if (r["group"],*r["key"]) in common and r["disposition"]=="ACCEPT"]
    subset = {**profile,"views":{v:{"frames":[r for r in profile["views"][v]["frames"] if (r["group"],r["page"],r["locus"]) in common]}
                                  for v in ("ZL_EVA","IT_EVA")}}
    matched,checks = keys.projection(skim,subset,split,metadata,owned)
    for v in parent.VIEWS:
        assert checks[v]["parsed"]==len(common)
        full[v][1].update(COMMON=matched[v][1]["ALL"],COMMON_SECTION=matched[v][1]["SAME_SECTION"])
    log["common_group_page_locus_style"] = sorted(shared)
    return full,log


def games(own,other,query,audit):
    # One row per position. Complete words make all row totals equal within each table.
    width = len(query)
    assert width >= 2
    for x in (own,other,query):
        assert np.all(x.sum(axis=1)==x[0].sum()) and x[0].sum()>0
    p = other/other[0].sum()
    q = query/query[0].sum()
    i,j = np.triu_indices(width,1)
    diff = own[i]-own[j]
    first = .5*(1+np.sign(diff))
    pair_target = np.mean(.5*np.sum(first*q[i]+(1-first)*q[j],axis=1))
    pair_ceiling = np.mean(.5*np.maximum(p[i],p[j]).sum(axis=1))
    winners = own==own.max(axis=0)
    readers = winners/winners.sum(axis=0)
    full_target = (q*readers).sum()/width
    full_ceiling = p.max(axis=0).sum()/width
    if audit:
        direct = .5+.25*sum(np.abs(p[a]-p[b]).sum() for a,b in combinations(range(width),2))/len(i)
        assert abs(direct-pair_ceiling)<1e-10
        target = .5+np.mean(.25*np.sum(np.sign(diff)*(q[i]-q[j]),axis=1))
        assert abs(target-pair_target)<1e-10
        active = np.flatnonzero(query.sum(axis=0))
        votes = sum(sum(int(query[pos,c]) for pos in np.flatnonzero(winners[:,c]))/winners[:,c].sum() for c in active)
        assert abs(votes/query.sum()-full_target)<1e-10
    return np.array([pair_target,pair_ceiling,full_target,full_ceiling])


def solve(rows,alphabet,audit,checkpoint):
    zero = np.zeros(len(alphabet),dtype=np.int64)
    totals = defaultdict(lambda:zero.copy())
    docs = Counter()
    for r in rows.values():
        for key,c in r.items():
            totals[key] += c
            docs[key] += 1
    result = {s:{} for s in "AB"}
    for g,held in sorted(rows.items()):
        parts = {}
        for style,other in (("A","B"),("B","A")):
            strata = []
            for (s,section,n,idx,final),counts in sorted(held.items()):
                if s!=style or idx!=0 or n<2:
                    continue
                training = []
                for label in (style,other):
                    coords = [(label,section,n,j,final) for j in range(n)]
                    if any(docs[k]-int(k in held)<2 for k in coords):
                        break
                    train = np.array([totals[k]-held.get(k,zero) for k in coords])
                    if train[0].sum()<20:
                        break
                    training.append(train)
                if len(training)!=2:
                    continue
                query = np.array([held[s,section,n,j,final] for j in range(n)])
                scores = games(*training,query,audit)
                strata.append(dict(cell=[section,n,final],words=int(counts.sum()),scores=scores.tolist()))
            if strata:
                weights = [r["words"] for r in strata]
                scores = np.average([r["scores"] for r in strata],weights=weights,axis=0)
                parts[style] = dict(words=sum(weights),scores=scores.tolist(),strata=strata)
                result[style][g] = parts[style]
        checkpoint(g,parts)
    return result


def evaluate(rows,seed):
    if len(rows)<2:
        return dict(status="INSUFFICIENT_SUPPORT",groups=len(rows))
    n = len(rows)
    scores = np.array([r["scores"] for r in rows.values()])
    delta = scores[:,[0,2]]-scores[:,[1,3]]
    omit = np.vstack((delta.mean(axis=0),(delta.sum(axis=0)-delta)/(n-1)))
    boot = np.random.default_rng(seed).integers(n,size=(2000,n))
    ci = np.quantile(delta[boot].mean(axis=1),[.025,.975],axis=0)
    low,high = omit.min(axis=0),omit.max(axis=0)
    win = (low>.015)&(ci[0]>.005)
    no_excess = (high<.005)&(ci[1]<.015)
    words = sum(r["words"] for r in rows.values())
    if n<8 or words<300:
        status="INSUFFICIENT_SUPPORT"
    elif win.all():
        status="BOTH_POSITION_CEILINGS_EXCEEDED"
    elif win.any():
        status="PAIR_CEILING_EXCEEDED" if win[0] else "FULL_CEILING_EXCEEDED"
    elif no_excess.all():
        status="NEITHER_GAME_SHOWS_MATERIAL_EXCESS"
    else:
        status="UNRESOLVED"
    return dict(status=status,groups=n,words=words,scores=scores.mean(axis=0).tolist(),delta=delta.mean(axis=0).tolist(),
                omission_low=low.tolist(),omission_high=high.tolist(),interval=ci.tolist())
