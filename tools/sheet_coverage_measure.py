"""Exact expected spelling coverage with the background fixed for each matched offer."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from math import comb

def average(values):
    return sum(values,F())/len(values) if values else None


def donor_missing(query,background,donor,m):
    """Expected unseen occurrences and distinct types after m draws without replacement."""
    n=donor.total()
    assert 0<=m<=n
    denominator=comb(n,m)
    missing_tokens=missing_types=0
    for word,count in query.items():
        if word not in background:
            absent=comb(n-donor[word],m)
            missing_tokens+=count*absent
            missing_types+=absent
    return dict(tokens=F(missing_tokens,denominator),types=F(missing_types,denominator))


def measure(query,bg,mate,foil):
    q=query.total()
    m=min(mate.total(),foil.total())
    missing={}
    for label,donor,size in (("background",mate,0),("restore_mate",mate,m),
                             ("restore_foil",foil,m),("delete_foil",mate,mate.total()),
                             ("delete_mate",foil,foil.total())):
        missing[label]=donor_missing(query,bg,donor,size)
    full=bg|mate.keys()|foil.keys()
    missing["full"]=dict(tokens=F(sum(v for w,v in query.items() if w not in full)),
                         types=F(sum(w not in full for w in query)))
    coverage={k:100*(1-v["tokens"]/q) if q else None for k,v in missing.items()}
    return dict(query_tokens=q,query_types=len(query),mate_tokens=mate.total(),foil_tokens=foil.total(),
                m=m,missing=missing,coverage_pct=coverage,
                delta_pp=coverage["restore_mate"]-coverage["restore_foil"] if q and m else None)


def hierarchy(rows):
    by_query=defaultdict(list)
    for r in rows:
        by_query[r["quire"],r["query"]].append(r["delta_pp"])
    queries={q:average(ds) if None not in ds else None for (_,q),ds in by_query.items()}
    by_quire=defaultdict(list)
    for k,q in by_query:
        by_quire[k].append(queries[q])
    quires={k:average(ds) if None not in ds else None for k,ds in by_quire.items()}
    def panel(d):
        known=[v for v in d.values() if v is not None]
        absent=len(d)-len(known)
        return dict(point=average(known) if not absent else None,supported=average(known),
                    support=[len(known),len(d)],bounds=[
                        (sum(known,F())+s*100*absent)/len(d) for s in (-1,1)])
    return dict(queries=queries,quires=quires,panel=panel(quires),
                omit_quire={k:panel({j:v for j,v in quires.items() if j!=k}) for k in quires})


def calculate(frame,stocks):
    result={}
    for w,bank in stocks.items():
        train=[g for g,split in frame["groups"].items() if split=="train"]
        rows=[]
        for offer in frame["offers"]:
            q,m,f=("f"+str(offer[k]) for k in ("query","mate","foil"))
            bg={word for g in train if g not in {m,f} for word in bank[g]}
            rows.append({**offer,**measure(bank[q],bg,bank[m],bank[f])})
        result[w]=dict(offers=rows,all=hierarchy(rows),direction=hierarchy([r for r in rows if r["same_direction"]]))
    return result
