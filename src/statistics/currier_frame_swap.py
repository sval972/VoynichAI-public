"""Predict the assignment of two missing signs in exactly matched A/B word frames."""
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import combinations
from math import fsum,log2
import string
import numpy as np
from src.statistics import leaf_pairing as parent

PANELS=("ALL","SAME_SECTION")


def project(ledger,profile,split,metadata,fold_doc,owned=False):
    assert profile["source_role"]=="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE" and not profile["protected_access"]
    folds=fold_doc["folds"]
    assert set(folds)=={g for g,a in split.items() if a["split"]=="train"} and len(set(folds.values()))==5
    signatures=defaultdict(set)
    ids=set()
    for r in metadata:
        s,g,p,k=r["source"],r["folio_group"],r["page"],r["locus_id"]
        assert g in folds and r["split"]=="train" and p in split[g]["pages"]
        if s in parent.HASH:
            assert owned or parent.HASH[s]==r["source_sha256"]
            ids.add((s,g,p,k))
            signatures[s,p].add(tuple((r["states"][z],r["codes"][z]) for z in "LI"))
    all_tables={}
    log={}
    for v in parent.VIEWS:
        src=parent.SOURCE[v]
        alphabet=set(string.ascii_letters+string.digits if v=="FG_FSG" else string.ascii_lowercase)
        if v=="FG_FSG":rows=((r["group"],*r["key"],r) for r in ledger if r["disposition"]=="ACCEPT")
        else:rows=((r["group"],r["page"],r["locus"],r) for r in profile["views"][v]["frames"])
        table={m:defaultdict(lambda:defaultdict(Counter)) for m in PANELS}
        dispositions=Counter()
        seen=set()
        for g,p,k,r in rows:
            assert (src,g,p,k) in ids and (p,k) not in seen
            seen.add((p,k))
            if (p,k)==parent.MASKED:
                dispositions["masked"]+=1
                continue
            values=signatures[src,p]
            lang={l for l,i in values}
            sec={i for l,i in values}
            if len(lang)!=1 or next(iter(lang)) not in (("known","A"),("known","B")):
                dispositions["unknown_or_mixed_style"]+=1
                continue
            style=next(iter(lang))[1]
            section=next(iter(sec))[1] if len(sec)==1 and next(iter(sec))[0]=="known" else None
            words=r["words"] if v=="FG_FSG" else r["text"].split(" ")
            if not words or any(not w or set(w)-alphabet for w in words):
                dispositions["outside_alphabet_record"]+=1
                continue
            dispositions[style+"_records"]+=1
            for rank,w in enumerate(words):
                if len(w)<3:continue
                for j,c in enumerate(w):
                    h=(w[:j],w[j+1:])
                    for m in PANELS:
                        if m=="SAME_SECTION" and section is None:continue
                        cell=(section if m=="SAME_SECTION" else "",len(w),j,rank==len(words)-1)
                        table[m][g,style][cell,h][c]+=1
        all_tables[v]=table
        log[v]=dict(rows=len(seen),dispositions=dict(dispositions))
    return all_tables,folds,log


def contributions(a,b):
    values={}
    for x,y in combinations(sorted(a.keys()|b.keys()),2):
        n=a[x]+a[y]+b[x]+b[y]
        f=a[x]*b[y]
        r=a[y]*b[x]
        if f or r:values[x,y]=(Fraction(f,n),Fraction(r,n))
    return values


def fit_tables(rows,folds,fold):
    training={s:defaultdict(Counter) for s in "AB"}
    for (g,s),table in sorted(rows.items()):
        if folds[g]!=fold:
            for frame,counts in table.items():training[s][frame].update(counts)
    local={}
    broad=defaultdict(lambda:[Fraction(),Fraction()])
    for key in training["A"].keys()&training["B"].keys():
        c,h=key
        local[key]=contributions(training["A"][key],training["B"][key])
        for pair,(f,r) in local[key].items():
            broad[c,pair][0]+=f
            broad[c,pair][1]+=r
    return local,broad


def probabilities(key,pair,local,broad):
    f,r=local.get(key,{}).get(pair,(0,0))
    bf,br=broad.get((key[0],pair),(0,0))
    bf,br=Fraction(bf-f),Fraction(br-r)
    assert min(bf,br)>=0
    portable=(bf+Fraction(1,2))/(bf+br+1)
    specific=(f+2*portable)/(f+r+2)
    return portable,specific


def group_pair(left,right,local,broad,audit):
    events=units=0
    bits=[[],[]]
    credit=[0.,0.]
    varying=[0,0]
    for key in sorted(left.keys()&right.keys()):
        a,b=left[key],right[key]
        for x,y in combinations(sorted(a.keys()|b.keys()),2):
            f,r=a[x]*b[y],a[y]*b[x]
            n=f+r
            if not n:continue
            pp=probabilities(key,(x,y),local,broad)
            for j,p in enumerate(pp):
                assert 0<p<1
                if audit:
                    # Predict separately each direction; preserve exact rational denominators.
                    q=1-p
                    score=f*log2(2*float(p))+r*log2(2*float(q))
                else:
                    score=n+f*log2(float(p))+r*log2(float(1-p))
                bits[j].append(score)
                credit[j]+=f if p>Fraction(1,2) else r if p<Fraction(1,2) else .5*n
                varying[j]+=int(p!=Fraction(1,2))
            events+=n
            units+=1
    return dict(events=events,units=units,variable= varying,credit=credit,bits=[round(fsum(q),7) for q in bits])


def run(table,folds,audit,checkpoint):
    results=[]
    for fold in sorted(set(folds.values())):
        local,broad=fit_tables(table,folds,fold)
        gs={s:sorted(g for g,z in table if z==s and folds[g]==fold) for s in "AB"}
        for a in gs["A"]:
            for b in gs["B"]:
                if a==b:continue
                r=group_pair(table[a,"A"],table[b,"B"],local,broad,audit)
                results.append(dict(a=a,b=b,fold=fold,**r))
        checkpoint(fold,[r for r in results if r["fold"]==fold])
    return results


def evaluate(records,seed):
    rows=[r for r in records if r["events"]]
    if not rows:return dict(status="INSUFFICIENT_SUPPORT",pairs=0)
    x=np.array([[r["bits"][0],r["bits"][1],r["bits"][1]-r["bits"][0],r["credit"][0],r["credit"][1],r["credit"][1]-r["credit"][0]] for r in rows])/np.array([r["events"] for r in rows])[:,None]
    a,b=({r[s] for r in rows} for s in ("a","b"))
    groups=sorted(a|b)
    folds=sorted({r["fold"] for r in rows})
    folds_arr=np.array([r["fold"] for r in rows])
    ia=np.array([groups.index(r["a"]) for r in rows])
    ib=np.array([groups.index(r["b"]) for r in rows])
    mean=x.mean(axis=0)
    subsets=[(ia!=i)&(ib!=i) for i in range(len(groups))]+[folds_arr!=f for f in folds]
    cases=[mean]+[x[mask].mean(axis=0) for mask in subsets if any(mask)]
    low=np.min(cases,axis=0)
    rng=np.random.default_rng(seed)
    draws=[]
    for _ in range(2000):
        w=np.bincount(rng.integers(len(groups),size=len(groups)),minlength=len(groups))
        weight=w[ia]*w[ib]
        if weight.sum():draws.append(weight@x/weight.sum())
    ci=np.quantile(draws,[.025,.975],axis=0) if draws else np.array([mean,mean])
    units=sum(r["units"] for r in rows)
    variable=np.sum([r["variable"] for r in rows],axis=0)
    sufficient=min(len(a),len(b))>=8 and len(folds)>=4 and units>=100 and len(draws)>=1900
    passes=[bool(sufficient and variable[i]>=100 and low[i]>.02 and low[i+3]>.53 and ci[0,i]>0) for i in (0,1)]
    added=bool(passes[1] and low[2]>.02 and low[5]>.02 and ci[0,2]>0)
    if not sufficient:status="INSUFFICIENT_SUPPORT"
    elif added:status="FRAME_SPECIFIC_ADDITION"
    elif passes[0]:status="PORTABLE_STYLE_PREFERENCE"
    elif passes[1]:status="FRAME_FORECAST_ONLY"
    else:status="UNRESOLVED"
    return dict(status=status,forecast_passes=passes,frame_addition=added,pairs=len(rows),groups=[len(a),len(b)],folds=folds,units=units,
                events=sum(r["events"] for r in rows),variable=variable.tolist(),means=mean.tolist(),
                omission_minimum=low.tolist(),fixed_score_interval=ci.tolist(),resamples=len(draws))
