"""Audit fixed reader outputs and score the six page-two body occurrences."""
from collections import Counter
from hashlib import sha256
from itertools import product
from math import prod
import json
from pathlib import Path
from tools.culper_parallel_reader import solutions

ROOT=Path("results/preparation/culper_parallel")
PIN="38c562244d335acb6a145dd342b0b71c1591f905ff1e0e161dd5b167ad10f5c4"


def main():
    raw=(ROOT/"locked.json").read_bytes()
    assert sha256(raw).hexdigest()==PIN
    frozen=json.loads(raw)
    clauses=json.loads((ROOT/"fit_handles.json").read_bytes())["located"]
    # Independent enumeration across possible span widths without recursive alignment.
    for mode,visible in (("with_flanks",True),("order_only",False)):
        union={}
        counts=[]
        for slots,words in clauses:
            whole=set()
            for sizes in product(*(range(low,high+1) for _,_,low,high,_ in slots)):
                if sum(sizes)!=len(words):continue
                pos=0
                hits=[]
                for (kind,h,_,_,variable),n in zip(slots,sizes):
                    part=tuple(words[pos:pos+n]);pos+=n
                    if visible and kind=="clear" and not variable and part!=(h,):break
                    if kind=="code" and not variable:hits.append((h,part))
                else:whole.add(tuple(hits))
            counts.append(len(whole))
            for row in whole:
                for h,part in row:union.setdefault(h,set()).add(part)
        ref=frozen["located"][mode]
        assert counts==ref["local_tuple_counts"]
        assert {k:[tuple(t) for t in v] for k,v in ref["domains"].items()}=={k:sorted(v) for k,v in union.items()}
    # Extra diagnostic: authentic displaced word windows in the same dispatch
    # at the exact lengths of the true translation. Neither offer contains its true window.
    bag=[w for _,words in clauses for w in words]
    offsets=[]
    i=0
    for _,words in clauses:offsets.append(i);i+=len(words)
    false={}
    for direction in (0,1):
        wrong=[]
        for i,(slots,words) in zip(offsets,clauses):
            n=len(words)
            others=[j for j in range(len(bag)-n+1) if j+n<=i or j>=i+n]
            loc=sorted(others,key=lambda j:(abs(i-j),j))[direction]
            wrong.append([slots,bag[loc:loc+n]])
        false[str(direction)]={m:solutions(wrong,v)[0] is not None for m,v in (("with_flanks",True),("order_only",False))}
    key=json.loads((ROOT/"grade_handles.json").read_bytes())
    common=Counter(bag)
    most=[(w,) for w,n in common.items() if n==max(common.values())]
    modes={m:d["domains"] for m,d in frozen["located"].items()}
    modes["frequency_only"]={k:most for k in set().union(*(r["ids"] for r in key))}
    scores={}
    for m,domains in modes.items():
        count=Counter()
        for row in key:
            opts=[domains.get(k,[]) for k in row["ids"]]
            answer=set(tuple(x) for arm in opts for x in arm)
            if not all(opts) or len(answer)!=1: verdict="abstain"
            elif row["words"] is None:verdict="release_on_blank"
            else:verdict="exact" if answer=={tuple(row["words"])} else "wrong"
            count[verdict]+=1
            if row["words"] is None:count["blank"]+=1
        scores[m]=dict(count)
    return dict(fit_occurrences=sum(k[0]=="code" for slots,_ in clauses for k in slots),
                fit_types=len(frozen["located"]["with_flanks"]["domains"]),
                fit_tuple_products={m:prod(d["local_tuple_counts"]) for m,d in frozen["located"].items()},
                length_matched_wrong_feasible=false,held_occurrences=len(key),
                held_distinct_positions=len(key),scores=scores)

if __name__=="__main__":
    out=main()
    (ROOT/"grades.json").write_text(json.dumps(out,indent=2)+"\n")
    print(out)
