"""Descriptive cross-collection check on already opened intervention controls."""
from collections import Counter,defaultdict
from hashlib import sha256
import json
from math import log2
from pathlib import Path
from statistics import mean

ROOT=Path("results/feasibility/abbr_direction")


def panel(runs,folds):
    out={}
    symbols=set()
    for held in (0,1):
        prior=defaultdict(Counter)
        context=defaultdict(Counter)
        vocab=set()
        for r in runs:
            if folds[r["group"]]==held:
                continue
            for word in r["words"]:
                symbols.update(word)
                w=tuple(word)
                vocab.add(w)
                if len(w)>=2:
                    cell=min(8,len(w))
                    prior[cell][w[-1]]+=1
                    context[cell,w[-2]][w[-1]]+=1
        mass={k:v.total() for k,v in prior.items()}
        paired_mass={k:v.total() for k,v in context.items()}
        seen=defaultdict(set)
        for r in runs:
            g=r["group"]
            if folds[g]!=held:
                continue
            acc=out.setdefault(g,Counter())
            for word in r["words"]:
                w=tuple(word)
                acc["tokens"]+=1
                if len(w)<2:
                    continue
                k=min(len(w),8)
                z=w[-1]
                cell=k,w[-2]
                p=(prior[k][z]+1/65536)/(mass.get(k,0)+1)
                q=(context[cell][z]+8*p)/(paired_mass.get(cell,0)+8)
                gain=log2(q/p)
                for role in ("all","novel") if w not in vocab and w not in seen[g] else ("all",):
                    acc[role+"_n"]+=1
                    acc[role+"_gain"]+=gain
                    acc[role+"_loss"]-=log2(p)
                seen[g].add(w)
    counts={}
    values={}
    for role in ("all","novel"):
        supported=[v for v in out.values() if v[role+"_n"]]
        counts[role]=dict(groups=len(supported),words=sum(v[role+"_n"] for v in supported),
                          total_groups=len(out),max_group_weight=(1/len(supported) if supported else None))
        for k in ("gain","loss"):
            values[role+"_"+k]=mean(v[role+"_"+k]/v[role+"_n"] for v in supported) if supported else None
    return dict(counts=counts,values=values,tokens=sum(v["tokens"] for v in out.values())),symbols


def call(features,bank):
    if any(x is None for x in features) or any(x is None for v in bank.values() for x in v):
        return None,{}
    dist={k:mean(abs(a-b) for a,b in zip(features,v,strict=True)) for k,v in bank.items()}
    order=sorted(dist,key=dist.get)
    best=order[0]
    return (best if dist[best]<=.10 and (len(order)==1 or dist[order[1]]-dist[best]>.025) else None),dist


def main():
    key=json.loads((ROOT/"opened_custody_key.json").read_bytes())
    commit=json.loads((ROOT/"custody_commitment.json").read_bytes())
    assert sha256((ROOT/"opened_custody_key.json").read_bytes()).hexdigest()==commit["key_sha256"]
    profiles={}
    for handle,meta in key["offers"].items():
        raw=(Path("tmp/abbr_direction_blind")/(handle+".json")).read_bytes()
        assert sha256(raw).hexdigest()==meta["sha256"]==commit["offers"][handle]
        offer=json.loads(raw)
        counts=key["support"][meta["collection"]]["family_tokens"]
        totals=[0,0]
        folds={}
        for g,n in sorted(counts.items(),key=lambda r:(-r[1],r[0])):
            f=0 if totals[0]<=totals[1] else 1
            folds[meta["groups"][g]]=f
            totals[f]+=n
        sides=[]
        symbols=[]
        for s,side in enumerate(offer["sides"]):
            t,inventory=panel(side["runs"],folds)
            assert t["tokens"]==sum(counts.values())
            # Private bijection per offer and side; labels have no cross-offer meaning.
            rename=lambda c:((17+2*s)*c+9203)%65536
            alt=[dict(group=r["group"],words=[[rename(c) for c in w] for w in r["words"]]) for r in side["runs"]]
            assert panel(alt,folds)[0]==t
            sides.append(t)
            symbols.append(inventory)
        profile={}
        for method,metric in (("context","gain"),("position","loss")):
            values=[row["values"] for row in sides]
            profile[method]=[abs(values[0][r+"_"+metric]-values[1][r+"_"+metric]) for r in ("all","novel")]
        profiles[meta["collection"],meta["kind"]]=dict(sides=sides,profile=profile,fold_tokens=totals,
                       private_types=[len(symbols[0]-symbols[1]),len(symbols[1]-symbols[0])])
    results=[]
    for held,ref in (("BnF24432","Fontenay"),("Fontenay","BnF24432")):
        for kind in ("true","sham","unchanged"):
            for method in ("context","position"):
                features=profiles[held,kind]["profile"][method]
                for present in (True,False):
                    bank={r:profiles[ref,r]["profile"][method] for r in ("true","sham","unchanged")
                          if present or r!=kind}
                    result,dist=call(features,bank)
                    results.append(dict(held=held,kind=kind,method=method,present=present,call=result,distances=dist))
    doc=dict(profiles={"/".join(k):v for k,v in profiles.items()},results=results)
    path=Path("results/preparation/phase1/paired_endings.json")
    data=(json.dumps(doc,sort_keys=True,indent=2)+"\n").encode()
    if path.exists() and path.read_bytes()!=data:
        raise ValueError("prior calculation changed")
    path.write_bytes(data)
    print([(r["held"],r["kind"],r["method"],r["present"],r["call"]) for r in results])


if __name__=="__main__":
    main()
