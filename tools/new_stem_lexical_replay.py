"""Independent nested-loop replay on the historical offers, including raw support."""
from collections import defaultdict
from functools import lru_cache
import json
from pathlib import Path
from tools.abbr_direction_custody import digest,dump,immutable

BASE=Path("results/feasibility/new_stem_expansion")
BLIND=Path("tmp/new_stem_lexical_blind")


@lru_cache(maxsize=None)
def distance(a,b):
    if not a or not b:
        return max(len(a),len(b))
    return min(1+distance(a[1:],b),1+distance(a,b[1:]),
               (a[0]!=b[0])+distance(a[1:],b[1:]))


def edits(a,b):
    k=len(b)-len(a)+1
    for i in range(len(a)):
        insert=b[i:i+k]
        if 2<=k<=4 and len(insert)==k and a[:i]+insert+a[i+1:]==b:
            yield i,(a[i],insert)


def audit(block):
    words={tuple(r["w"]) for r in block["fit"]}
    table=defaultdict(set)
    for a in words:
        if len(a)<3:continue
        for b in words:
            for i,p in edits(a,b):
                table[p].add((a,i))
    rows={}
    for trial in block["queries"]:
        a=tuple(trial["word"])
        scores=defaultdict(list)
        for choice in trial["offer"]:
            options=[(0,0,0)]
            for i,p in edits(a,tuple(choice["w"])):
                supporting=table.get(p,set())
                edges={w for w,j in supporting if (i==0 or i==len(a)-1) and
                       (i==0)==(j==0) and (i==len(a)-1)==(j==len(w)-1)}
                d=[distance(a[:i],w[:j])+distance(a[i+1:],w[j+1:]) for w,j in supporting]
                options.append((len({w for w,j in supporting}),max(0,6-min(d)) if d else 0,len(edges)))
            for t,name in enumerate(("rewrite","copy","affix")):
                scores[name].append(max(z[t] for z in options))
            scores["frequency"].append(choice["n"])
        calls={}
        for name,s in scores.items():
            winners=[i for i in range(3) if s[i]>=3 and all(s[i]>=2*s[j]+1 for j in range(3) if j!=i)]
            calls[name]=winners[0] if len(winners)==1 else None
        rows[trial["id"]]=dict(scores=scores,calls=calls)
    return rows


def main():
    raw=(BASE/"lexical_calls.json").read_bytes()
    assert digest(raw)=="1654ab72fb5fa5b28af3486ceec71e60449e0adba1fe9f1929490ba50b15a649"
    saved=json.loads(raw)
    com=json.loads((BASE/"lexical_preflight.json").read_bytes())
    rec={}
    for key,sha in com["payload_sha256"].items():
        raw=(BLIND/(key+".json")).read_bytes()
        assert digest(raw)==sha
        computed=audit(json.loads(raw))
        assert {i:r["calls"] for i,r in computed.items()}==saved[key]
        rec[key]=computed
    immutable(BASE/"lexical_independent_replay.json",dump(rec))
    print(len(rec),"blocks, 24 calls reproduced exactly")

if __name__=="__main__":
    main()
