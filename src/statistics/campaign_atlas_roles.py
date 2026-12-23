"""Leave-one-physical-group-out prediction of IVTFF container versus fragment tags."""
from collections import Counter, defaultdict
from itertools import product
from math import log2
from statistics import mean


def grams(word):
    return list(zip("^"+word,word+"$"))


def compare(records, witness, group_by_page):
    observations=[]
    for r in records:
        if r["stratum"]!="pharmaceutical":
            continue
        matches=[w for w in r["witnesses"] if w["source_id"]==witness]
        if len(matches)>1:
            raise ValueError("Duplicate witness")
        if matches:
            w=matches[0]
            tokens=w["strict_tokens"]
            if (w["locus_type"] in {"Lc","Lf"} and not w["invalid_locus"] and not w["flags"]
                and not w["alternatives"] and tokens and len(tokens)==1):
                observations.append((group_by_page[r["page"]],r["page"],r["inscription_id"],w["locus_type"],tokens[0]))
    result={}
    for g in sorted(set(group_by_page.values())):
        fit=[r for r in observations if r[0]!=g]
        test=[r for r in observations if r[0]==g]
        counts={role:Counter(b for *_,c,w in fit if c==role for b in grams(w)) for role in ("Lc","Lf")}
        if not all(counts.values()):
            result[g]=dict(eligible=len(test),pairs=[],reason="missing training role")
            continue
        # Fixed 25 basic EVA signs and two distinct word-edge marks.
        totals={c:v.total()+.5*27**2 for c,v in counts.items()}
        def score(word):
            return mean(log2((counts["Lc"][b]+.5)*totals["Lf"]/((counts["Lf"][b]+.5)*totals["Lc"])) for b in grams(word))
        frequency=Counter(r[-1] for r in fit)
        buckets=defaultdict(lambda:defaultdict(list))
        for _,page,ident,role,word in test:
            buckets[page,len(word),min(2,frequency[word])][role].append((ident,word))
        pairs=[]
        for (page,length,band),roles in sorted(buckets.items()):
            for (i,a),(j,b) in zip(sorted(roles["Lc"]),sorted(roles["Lf"])):
                diff=score(a)-score(b)
                pairs.append(dict(page=page,container=i,fragment=j,length=length,frequency_band=band,
                                  margin=diff,correct=float(diff>0)+.5*(diff==0)))
        result[g]=dict(eligible=len(test),pairs=pairs)
    rates={g:mean(p["correct"] for p in r["pairs"]) for g,r in result.items() if r["pairs"]}
    if not rates:
        return dict(groups=result,rates={},accuracy=None,one_sided_group_flip=None)
    deltas=[p-.5 for p in rates.values()]
    randomization=[sum(x*s for x,s in zip(deltas,signs)) for signs in product((-1,1),repeat=len(deltas))]
    return dict(groups=result,rates=rates,accuracy=mean(rates.values()),
                one_sided_group_flip=sum(x>=sum(deltas)-1e-12 for x in randomization)/len(randomization))
