"""Read only anonymous paired surfaces; return both E013 plug-in statistics and calls."""
from collections import Counter
from hashlib import sha256
import json
from math import fsum,log2
from pathlib import Path
from random import Random

OUT = Path("results/feasibility/abbr_direction")


def metric(pairs, neighbor=False):
    table=Counter(pairs)
    n=sum(table.values())
    if not n:
        return None
    left,right=Counter(),Counter()
    for (a,b),v in table.items():
        left[a]+=v
        right[b]+=v
    entropy=lambda x:-fsum((v/n)*log2(v/n) for v in x.values())
    if neighbor:
        bits=entropy(left)+entropy(right)-entropy(table)
        direct=fsum((v/n)*log2(v*n/(left[a]*right[b])) for (a,b),v in table.items())
    else:
        bits=entropy(table)-entropy(left)
        direct=fsum((v/n)*log2(left[a]/v) for (a,b),v in table.items())
    assert abs(bits-direct)<1e-10
    return bits


def pairs(runs):
    internal,edges=[],[]
    multi=tokens=0
    for r in runs:
        ws=r["words"]
        assert ws and all(ws)
        tokens+=len(ws)
        multi+=len(ws)>=2
        internal.extend((a,b) for w in ws for a,b in zip(w,w[1:]))
        edges.extend((u[-1],v[0]) for u,v in zip(ws,ws[1:]))
    return internal,edges,dict(tokens=tokens,runs=len(runs),multi_runs=multi,internal=len(internal),edges=len(edges))


def prefix(x,limit):
    total=0
    for r in x:
        total+=len(r["words"])
        if total>limit:
            break
        yield r


def direction(values):
    if any(v is None for row in values for v in row):
        return None
    d=[b-a for a,b in zip(*values)]
    return 0 if min(d)>1e-12 else 1 if max(d)<-1e-12 else None


def score(paired,subsample=False):
    parsed=[pairs(rs) for rs in paired]
    counts=[r[2] for r in parsed]
    assert counts[0]["edges"]==counts[1]["edges"] and counts[0]["tokens"]==counts[1]["tokens"]
    metrics=[[metric(internal),metric(edges,True)] for internal,edges,_ in parsed]
    out=dict(counts=counts,metrics=metrics,descriptive=direction(metrics))
    adequate=counts[0]["multi_runs"]>=100 and counts[0]["edges"]>=1000
    out.update(adequate=adequate,call=out["descriptive"] if adequate else None)
    if subsample:
        m=min(len(r[0]) for r in parsed)
        out["equal_pair_sensitivity"]=[]
        for seed in range(8):
            sample=[]
            for internal,edges,_ in parsed:
                selected=Random(seed).sample(internal,m) if len(internal)>m else internal
                sample.append([metric(selected),metric(edges,True)])
            out["equal_pair_sensitivity"].append(dict(metrics=sample,internal_pairs=m,direction=direction(sample)))
    return out


def main():
    commit=json.loads((OUT/"custody_commitment.json").read_bytes())
    answers={}
    for ident,digest in commit["offers"].items():
        data=(Path("tmp/abbr_direction_blind")/(ident+".json")).read_bytes()
        assert sha256(data).hexdigest()==digest
        sides=[s["runs"] for s in json.loads(data)["sides"]]
        signature=lambda runs:[(r["group"],len(r["words"])) for r in runs]
        assert signature(sides[0])==signature(sides[1])
        budgets={k:score([list(prefix(rs,k)) for rs in sides],k==20000) for k in (1000,5000,10000,20000)}
        groups=sorted({r["group"] for r in sides[0]})
        families={g:score([[r for r in rs if r["group"]==g] for rs in sides]) for g in groups}
        answers[ident]=dict(call=budgets[20000]["call"],budgets=budgets,families=families)
    output=OUT/"blind_calls.json"
    if output.exists():
        assert json.loads(output.read_bytes())==json.loads(json.dumps(answers))
    else:
        with output.open("x",encoding="utf8") as f:
            json.dump(answers,f,indent=2)
            f.write("\n")
    print(sha256(output.read_bytes()).hexdigest())


if __name__=="__main__":
    main()
