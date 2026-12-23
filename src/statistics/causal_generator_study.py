"""Cross-physical-group forecast and generation assessment for three causal word laws."""
from collections import Counter,defaultdict
from hashlib import sha256
from math import comb,log2,fsum
from itertools import combinations
from random import Random
from string import ascii_lowercase
import json
from src.statistics import causal_spelling_lists as model
from src.statistics.word_allocation import interval,shorter_forms

METRICS=("unfamiliar","repeat","indel","triple")
PANELS=("ALL","FAMILIAR","UNFAMILIAR","DIFFERENTIAL")


def measure(lines,stock,audit=False):
    numer=[0]*4;denom=[0]*4
    for words in lines:
        freq=Counter(words);links=Counter();n=len(words)
        numer[0]+=sum(k for w,k in freq.items() if w not in stock)
        if audit:
            neighbors=defaultdict(set)
            for a,b in combinations(words,2):
                if a==b:numer[1]+=1
                elif abs(len(a)-len(b))==1:
                    x,y=sorted((a,b),key=len)
                    if any(y[:i]+y[i+1:]==x for i in range(len(y))):
                        numer[2]+=1;neighbors[x].add(y);neighbors[y].add(x)
            triples={tuple(sorted((x,c,y))) for c,adj in neighbors.items() for x,y in combinations(adj,2)}
            numer[3]+=len(triples)
        else:
            numer[1]+=sum(comb(k,2) for k in freq.values())
            for long,k in freq.items():
                for short in shorter_forms(long)&freq.keys():
                    numer[2]+=k*freq[short]
                    links[long]+=1;links[short]+=1
            # Single-indel graphs are triangle-free. Every wedge has a unique middle.
            numer[3]+=sum(comb(d,2) for d in links.values())
        denom[0]+=n;denom[1]+=comb(n,2);denom[2]+=comb(n,2);denom[3]+=1
    return dict(numer=numer,denom=denom)


def score(core,law,rows,rates):
    table={p:dict(n=0,bits=[0.,0.,0.]) for p in PANELS}
    active=0;digest=sha256()
    for row,w,event in model.history_events(core,law,rows):
        probs=model.probabilities(event,rates)
        assert all(0<p<=1+1e-12 for p in probs)
        labels=["ALL","FAMILIAR" if w in core.counts else "UNFAMILIAR"]
        if event[3]:active+=1
        if abs(log2(probs[1]/probs[2]))>1e-10:labels.append("DIFFERENTIAL")
        for name in labels:
            cell=table[name];cell["n"]+=1
            for j,p in enumerate(probs):cell["bits"][j]+=log2(p)
        digest.update(json.dumps([row["locus"],w,[round(log2(p),7) for p in probs]],separators=(",",":")).encode()+b"\n")
    return dict(panels=table,donor_active=active,rounded_trajectory_sha256=digest.hexdigest())


def summarize(ledger,cohorts):
    contrasts={}
    for name in PANELS:
        book=[v["score"]["panels"][name] for _,v in sorted(ledger.items()) if v["score"]["panels"][name]["n"]]
        for a,b in ((1,0),(2,0),(1,2)):
            key=name+"/"+model.MODELS[a]+"-"+model.MODELS[b]
            if not book:
                contrasts[key]=dict(status="SPARSE",n=0,groups=0);continue
            d=interval([(t["bits"][a]-t["bits"][b])/t["n"] for t in book],2258111)
            n=sum(t["n"] for t in book);status="SPARSE"
            if n>=200 and len(book)>=20:
                status="OPEN"
                if d["min_delete"]>.02 and d["low"]>0:status="GAIN"
                elif d["max_delete"]<-.02 and d["high"]<0:status="LOSS"
                elif max(d["high"],d["max_delete"])<=.02 and min(d["low"],d["min_delete"])>=-.02:status="PARITY"
            contrasts[key]=dict(status=status,n=n,groups=len(book),**d)
    adequacy={}
    for i,m in enumerate(model.MODELS):
        ms={}
        for j,metric in enumerate(METRICS):
            keep=[g for g in sorted(ledger) if ledger[g]["observed"]["denom"][j]]
            vals=[ledger[g]["observed"]["numer"][j]/ledger[g]["observed"]["denom"][j] for g in keep]
            sim=[fsum(ledger[g]["generated"][m][d]["numer"][j]/ledger[g]["generated"][m][d]["denom"][j]
                      for g in keep)/len(keep) for d in range(cohorts)]
            actual=fsum(vals)/len(vals)
            ms[metric]=dict(observed=actual,mean=fsum(sim)/cohorts,low=min(sim),high=max(sim),
                            within=min(sim)-1e-12<=actual<=max(sim)+1e-12)
        adequacy[m]=dict(metrics=ms,all_within=all(x["within"] for x in ms.values()))
    return contrasts,adequacy


def evaluate_view(rows,view,audit,cohorts=19,alphabet=ascii_lowercase,checkpoint=lambda *a:None,emit=lambda *a:None):
    folds=sorted({r["fold"] for r in rows});assert folds==list(range(5))
    fits={};ledger={}
    for h in folds:
        reserve=(h+1)%5
        train=[r for r in rows if r["fold"] not in (h,reserve)]
        cal=[r for r in rows if r["fold"]==reserve]
        held=[r for r in rows if r["fold"]==h]
        groups=[{r["group"] for r in subset} for subset in (train,cal,held)]
        assert all(groups) and all(not a&b for i,a in enumerate(groups) for b in groups[i+1:])
        core=model.Fresh(train,alphabet,audit);law=model.EditLaw(train,core.counts,alphabet,audit)
        rates,counts=model.calibrate(core,law,cal)
        rates=tuple(round(w,10) for w in rates)
        fits[str(h)]=dict(structure=sorted(groups[0]),calibration=sorted(groups[1]),held=sorted(groups[2]),
            rates=rates,calibration_support=counts,training_stock=len(core.counts),
            lists={w:sorted(l) for w,l in sorted(law.table.items())})
        checkpoint(view,h,"fitted",fits[str(h)])
        for g in sorted(groups[2]):
            records=[r for r in held if r["group"]==g]
            actual=measure([r["words"] for r in records],core.counts,audit)
            scored=score(core,law,records,rates);generated={};hashes={}
            checkpoint(view,g,"observed",scored,actual)
            for mi,m in enumerate(model.MODELS):
                generated[m]=[];digests=[]
                for d in range(cohorts):
                    token=f"E2258/{view}/{h}/{g}/{m}/{d}"
                    rng=Random(int.from_bytes(sha256(token.encode()).digest(),"big"))
                    seq=model.generate(core,law,records,mi,rates,rng)
                    s=measure(seq,core.counts,audit);assert s["denom"]==actual["denom"]
                    generated[m].append(s);digests.append(sha256(json.dumps(seq,separators=(",",":")).encode()).hexdigest())
                    emit(view,g,m,d,seq,s,digests[-1])
                hashes[m]=digests
                checkpoint(view,g,m)
            ledger[g]=dict(score=scored,observed=actual,generated=generated,generated_sha256=hashes)
        core.base.cache_clear();law.choices.cache_clear()
    contrasts,adequacy=summarize(ledger,cohorts)
    return dict(fits=fits,ledger=ledger,contrasts=contrasts,adequacy=adequacy)


def decision(views):
    supported=all(v["contrasts"]["DIFFERENTIAL/LEX-EDIT"]["status"]!="SPARSE" for v in views.values())
    if not supported:return "SPARSE_DIFFERENTIAL"
    for m,required in (("LEX","GAIN"),("EDIT","LOSS")):
        if all(v["contrasts"]["ALL/LEX-EDIT"]["status"]==required and
               v["contrasts"]["ALL/"+m+"-RETURN"]["status"]=="GAIN" for v in views.values()):
            return m+("_JOINT" if all(v["adequacy"][m]["all_within"] for v in views.values()) else "_FORECAST_ONLY")
    return "OPEN_OR_MIXED"
