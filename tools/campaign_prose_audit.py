"""Independent exact within-page label randomization for the atlas decision."""
from collections import Counter,defaultdict
from itertools import combinations,product
import json
from math import isclose,log
from pathlib import Path
from statistics import mean

ROOT=Path(__file__).resolve().parents[1]


def independent(rows,ones):
    group_scores=defaultdict(list)
    for page in sorted({r["page"] for r in rows}):
        ids=[i for i,r in enumerate(rows) if r["page"]==page]
        leaf=rows[ids[0]]["group"]
        hist=[Counter(),Counter()]
        for i,r in enumerate(rows):
            if r["group"]!=leaf:
                hist[i in ones].update(r["words"])
        vocab=hist[0].keys()|hist[1].keys()
        bylength=[Counter(),Counter()]
        for c,h in enumerate(hist):
            for w,n in h.items():
                bylength[c][len(w)]+=n
        size=Counter(map(len,vocab))
        values=[[],[]]
        for i in ids:
            scores=[]
            for w in rows[i]["words"]:
                k=len(w)
                na,nb=bylength[0][k],bylength[1][k]
                if min(na,nb)==0:
                    continue
                base=(2*(hist[0][w]+hist[1][w])+1)/(2*(na+nb)+size[k]+1)
                a,b=[(h[w]+12*base)/(12+n) for h,n in zip(hist,(na,nb))]
                scores.append(log(b/a))
            if len(scores)>=6:
                values[i in ones].append(mean(scores))
        if all(values):
            group_scores[leaf].append(mean(int(y>x)+.5*int(x==y) for x,y in product(*values)))
    return mean(mean(v) for v in group_scores.values()) if group_scores else None


if __name__=="__main__":
    base=ROOT/"results/E2360"
    results=json.loads((base/"vessel_prose.json").read_bytes())
    receipt={}
    for w,out in results.items():
        rows=out["cases"]
        ids=defaultdict(list)
        for i,r in enumerate(rows):
            ids[r["page"]].append(i)
        actual={i for i,r in enumerate(rows) if r["toes"]}
        rate=independent(rows,actual)
        choices=[list(combinations(ii,len(actual.intersection(ii)))) for ii in ids.values()]
        null=[independent(rows,set().union(*s)) for s in product(*choices)]
        if rate is None:
            assert out["accuracy"] is None
            p=None
        else:
            good=[v for v in null if v is not None]
            p=sum(v>=rate-1e-12 for v in good)/len(good)
            assert isclose(rate,out["accuracy"]) and isclose(p,out["exact_upper"])
        receipt[w]=dict(physical_permutations=len(null),accuracy=rate,upper_tail=p)
    (base/"vessel_prose_audit.json").write_bytes((json.dumps(receipt,indent=2)+"\n").encode())
    print(receipt)
