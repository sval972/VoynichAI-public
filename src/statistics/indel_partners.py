"""Proper held-group forecasts of a longer spelling conditional on an insertion pair."""
from collections import Counter,defaultdict
from fractions import Fraction
from math import fsum,log2
from string import ascii_lowercase

import numpy as np
from src.statistics import indel_margins as exact

VIEWS=("ZL_EVA","IT_EVA")
MODELS=("BASE","PAIR","RECOMB")


def sites(x):
    for i in range(len(x)+1):
        flank=(x[i-1] if i else "^",x[i] if i<len(x) else "$")
        kind="LEFT" if not i else "RIGHT" if i==len(x) else "INTERIOR"
        yield i,flank,kind


def fit(book,audit):
    expected,certificate=exact.margins(book,audit)
    rows,cols=Counter(),Counter()
    av,used,cls_av,cls_used,letters,local=Counter(),Counter(),Counter(),Counter(),Counter(),Counter()
    for (x,y),n in sorted(book.items()):
        assert set(x+y)<=set(ascii_lowercase) and x
        rows[x]+=n;cols[y]+=n
        choices=[]
        for i,f,k in sites(x):
            av[f]+=n;cls_av[k]+=n
            if audit:
                can=y[:i]+y[i+1:]==x
            else:
                can=x[:i]+y[i]+x[i:]==y
            if can:choices.append((i,f,k))
        assert choices
        part=Fraction(n,len(choices))
        for i,f,k in choices:
            used[f]+=part;cls_used[k]+=part;letters[y[i]]+=part;local[f,y[i]]+=part
    total=sum(rows.values())
    assert sum(letters.values())==sum(used.values())==total
    return dict(observed=book,expected=expected,rows=rows,cols=cols,available=av,used=used,
                class_available=cls_av,class_used=cls_used,letters=letters,local=local,total=total),certificate


def predictions(x,model):
    weights=defaultdict(float)
    alphabet=ascii_lowercase
    for i,flank,kind in sites(x):
        prior=(model["class_used"][kind]+1)/(model["class_available"][kind]+2)
        hazard=(model["used"][flank]+prior)/(model["available"][flank]+1)
        if model["total"]:
            denom=float(model["total"]+1)
        else:denom=1.
        count=model["used"][flank]
        for c in alphabet:
            p0=(float(model["letters"][c])+1/26)/denom
            p=(float(model["local"][flank,c])+p0)/(float(count)+1)
            weights[x[:i]+c+x[i:]]+=float(hazard)*p
    total=fsum(weights.values())
    longer=sum(model["cols"][y] for y in weights)
    k=model["rows"][x]
    laws={}
    for y,value in weights.items():
        base=(model["cols"][y]+value/total)/(longer+1)
        observed=model["observed"][x,y]
        expected=model["expected"].get((x,y),0)
        laws[y]=(base,(observed+base)/(k+1),(float(expected)+base)/(k+1))
    assert all(abs(fsum(p[j] for p in laws.values())-1)<1e-11 for j in range(3))
    assert min(min(p) for p in laws.values())>0
    return laws


def assess(groups):
    active=[g for g,r in sorted(groups.items()) if r["count"]]
    def contrast(a,b):
        effects=np.array([groups[g]["bits"][a]/groups[g]["count"]-groups[g]["bits"][b]/groups[g]["count"] for g in active])
        value=float(effects.mean())
        draws=np.random.Generator(np.random.PCG64(2251001)).integers(0,len(active),(2000,len(active)))
        lo,hi=map(float,np.quantile(effects[draws].mean(axis=1),[.025,.975]))
        deletes=[float((effects.sum()-x)/(len(active)-1)) for x in effects]
        if min(value,*deletes)>.05+1e-10 and lo>1e-10:status="POSITIVE"
        elif max(value,*deletes)<-.05-1e-10 and hi< -1e-10:status="NEGATIVE"
        elif min(value,lo,*deletes)>-.05+1e-10 and max(value,hi,*deletes)<.05-1e-10:status="EQUIVALENT"
        else:status="OPEN"
        return dict(mean=value,range=[lo,hi],deletions=[min(deletes),max(deletes)],status=status)
    s=dict(events=sum(r["count"] for r in groups.values()),groups=len(active),
           differing_vectors=sum(r["vectors"] for r in groups.values()),vector_groups=sum(r["vectors"]>0 for r in groups.values()),
           differing_outcomes=sum(r["outcomes"] for r in groups.values()),outcome_groups=sum(r["outcomes"]>0 for r in groups.values()))
    if any(s[k]<v for k,v in dict(events=100,groups=20,differing_vectors=40,vector_groups=12,
                                    differing_outcomes=20,outcome_groups=8).items()):
        return dict(support=s,status="INSUFFICIENT_PARTNER_DISCRIMINATION")
    contrasts={"PAIR_RECOMB":contrast("PAIR","RECOMB"),"PAIR_BASE":contrast("PAIR","BASE"),"RECOMB_BASE":contrast("RECOMB","BASE")}
    return dict(support=s,status=contrasts["PAIR_RECOMB"]["status"],contrasts=contrasts)


def evaluate(groups,rows,folds,audit,only_margins,checkpoint):
    results={}
    for vi,view in enumerate(VIEWS):
        counts={g:Counter() for g in groups}
        for r in rows:counts[r[0]].update(r[vi+1])
        total=Counter()
        for c in counts.values():total.update(c)
        certs={};ledgers={}
        for fold in range(5):
            training=Counter()
            held=[g for g in groups if folds[g]==fold]
            for g in groups:
                if folds[g]!=fold:training.update(counts[g])
            assert held and training and training+sum((counts[g] for g in held),Counter())==total
            if only_margins:
                _,cert=exact.margins(training,audit)
            else:
                model,cert=fit(training,audit)
                cache={}
                for g in held:
                    bits={m:[] for m in MODELS}
                    vectors=outcomes=unseen_edge=unseen_anchor=0
                    entries=[]
                    for (x,y),n in sorted(counts[g].items()):
                        if x not in cache:
                            probs=predictions(x,model)
                            diff=any(model["observed"][x,z]!=model["expected"].get((x,z),0) for z in probs)
                            cache[x]=(probs,diff)
                        probs,diff=cache[x]
                        p=probs[y]
                        occurs=model["observed"][x,y]!=model["expected"].get((x,y),0)
                        entries.append([x,y,n,*p,diff,occurs])
                        for m,t in zip(MODELS,p):bits[m].append(n*log2(t))
                        vectors+=n*diff;outcomes+=n*occurs
                        unseen_edge+=n*((x,y) not in training);unseen_anchor+=n*(model["rows"][x]==0)
                    ledgers[g]=dict(count=sum(counts[g].values()),vectors=vectors,outcomes=outcomes,
                                    unseen_edge=unseen_edge,unseen_anchor=unseen_anchor,events=entries,
                                    bits={m:fsum(b) for m,b in bits.items()})
            certs[str(fold)]=cert
            checkpoint(view,fold)
        results[view]=dict(certificates=certs,ledgers=ledgers,
                           assessment=dict(status="NOT_RUN_PREDICTIVE_SENSITIVITY_PARKED") if only_margins else assess(ledgers))
    cs=[c for v in results.values() for c in v["certificates"].values()]
    if all(10*c["minimum_overlap"]>=9*c["total"] for c in cs):ident="AT_LEAST_NINETY_PERCENT_FORCED"
    elif all(10*c["minimum_overlap"]<9*c["total"] for c in cs):ident="OVER_TEN_PERCENT_REASSIGNABLE"
    else:ident="MIXED_IDENTIFIABILITY"
    statuses={r["assessment"]["status"] for r in results.values()}
    status=next(iter(statuses)) if len(statuses)==1 else "MIXED_OR_OPEN"
    return dict(identifiability=ident,forecast_status=status,views=results)
