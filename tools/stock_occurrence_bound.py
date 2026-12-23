"""Cost in recorded token substitutions to silence each released integral price proof."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import gzip
import json
import sqlite3
import numpy as np

BASE=Path("results/E2389/r02")


def charges(cert, rows):
    prices={(w,r,s):q for w,r,s,q in rows}
    totals=[Counter() for _ in range(3)]
    for w,r,s,q in rows:
        totals[r][s]+=q
    values=[min(prices.get((w,0,w[:i]),0)+prices.get((w,1,w[i:j]),0)+prices.get((w,2,w[j:]),0)
                for i in range(len(w)+1) for j in range(i,len(w)+1)) for w in cert["words"]]
    budget=sum(sum(sorted(c.values(),reverse=True)[:44]) for c in totals)
    return values,budget


def direct(costs,values,target):
    if target<=0:return 0
    assert all(type(v) is int and v>=0 for v in values) and sum(values)<2**63
    best=np.zeros(sum(costs)+1,dtype=np.int64)
    for c,v in zip(costs,values,strict=True):
        best[c:]=np.maximum(best[c:],best[:-c]+v)
    return next(i for i,n in enumerate(best) if int(n)>=target)


def grouped_at(costs,values,limit):
    """An independent integer recurrence, grouping equal prices in tokens."""
    groups=defaultdict(list)
    for c,v in zip(costs,values,strict=True):
        if c<=limit and v: groups[c].append(v)
    table=[0]*(limit+1)
    for cost,group in sorted(groups.items()):
        sums=list(accumulate(sorted(group,reverse=True)[:limit//cost],initial=0))
        prev=table
        table=[max(prev[i-j*cost]+sums[j] for j in range(min(len(sums)-1,i//cost)+1))
               for i in range(limit+1)]
    return table


def check_source(cert,rows):
    # Second charge calculation enumerates prefix/suffix lengths instead of cut indices.
    by_word=defaultdict(lambda:[{}, {}, {}])
    per_role=[defaultdict(int) for _ in range(3)]
    for w,role,p,value in rows:
        by_word[w][role][p]=value
        per_role[role][p]+=value
    values=[]
    for w in cert["words"]:
        a,b,c=by_word[w]
        values.append(min(a.get(w[:l],0)+b.get(w[l:len(w)-r],0)+c.get(w[len(w)-r:],0)
                          for r in range(len(w)+1) for l in range(len(w)-r+1)))
    return values,sum(sum(v for _,v in Counter(g).most_common(44)) for g in per_role)


def run():
    evidence=json.loads((BASE/"evidence.json").read_bytes())
    path=BASE/"ledger.sqlite"
    assert sha256(path.read_bytes()).hexdigest()==evidence["files"]["ledger.sqlite"]
    result={}
    with sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True) as db:
        for panel,blob in db.execute("SELECT panel,certificate FROM attempts WHERE state='done'"):
            if not panel.startswith(("agreed_","IT_","ZL_")):continue
            assert sha256(blob).hexdigest()==evidence["panels"][panel]["certificate_sha256"]
            cert=json.loads(gzip.decompress(blob))
            costs=cert["counts"]
            records={}
            for label,rows in cert["prices"].items():
                values,budget=charges(cert,rows)
                assert (values,budget)==check_source(cert,rows)
                margin=sum(values)-budget
                k=direct(costs,values,margin)
                second=grouped_at(costs,values,k)
                assert second[k]>=margin and (k==0 or second[k-1]<margin)
                records[label]=dict(total_charge=sum(values),role_budget=budget,margin=margin,
                                    substitutions=k,before=second[k-1] if k else None,at=second[k])
            result[panel]=dict(tokens=sum(costs),types=len(costs),proofs=records,
                               direct=max(r["substitutions"] for r in records.values()))
    for p,r in result.items():
        # The r02 audit established expansion on identical occurrence counts.
        # No witness lower is carried back into agreed, nor across different slot costs.
        r["within_witness"]=max(r["direct"],result[p.replace("_compound","_raw")]["direct"])
    p=Path("results/E2389/occurrence_corollary.json")
    p.write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
    print({k:(v["direct"],v["within_witness"]) for k,v in result.items()})


if __name__=="__main__":run()
