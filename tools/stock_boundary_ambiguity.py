"""Count distinct best line divisions for the two E2392 constructive dictionaries."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from math import prod
from pathlib import Path
from tools.released_equal_lines import lines


def segment(stream,observed,vocabulary):
    # At each endpoint store cost, number of optimal paths, AND and OR of the
    # internal cut bitsets, and lexicographically first/last paths.
    base=set(observed)
    states=[None]*(len(stream)+1)
    states[0]=(len(base),1,0,0,(),())
    bound=max(map(len,vocabulary))
    for end in range(1,len(states)):
        inc=0 if end==len(stream) else (-1 if end in base else 1)
        bit=0 if end==len(stream) else 1<<end
        extra=(end,) if bit else ()
        options=[]
        for start in range(max(0,end-bound),end):
            if states[start] is None or stream[start:end] not in vocabulary:continue
            cost,n,andmask,ormask,first,last=states[start]
            options.append((cost+inc,n,andmask|bit,ormask|bit,first+extra,last+extra))
        if not options:continue
        optimum=min(o[0] for o in options)
        winners=[o for o in options if o[0]==optimum]
        both=winners[0][2];either=0
        for o in winners:both&=o[2];either|=o[3]
        states[end]=(optimum,sum(o[1] for o in winners),both,either,
                     min(o[4] for o in winners),max(o[5] for o in winners))
    if states[-1] is None:return None
    cost,n,all_cuts,any_cuts,first,last=states[-1]
    offsets=range(1,len(stream))
    return dict(cost=cost,count=n,always=[i for i in offsets if all_cuts>>i&1],
                optional=[i for i in offsets if (any_cuts^all_cuts)>>i&1],
                never=[i for i in offsets if not (any_cuts>>i&1)],first=list(first),last=list(last))


def run():
    base=Path("results/E2392")
    source=(base/"decision_evidence.json").read_bytes()
    old=json.loads(source)["views"]
    panels={};vocab={}
    for unit,p in old.items():
        assert p["witness"]==p["lattice"]
        stocks=p["witness"]["stocks"]
        assert max(map(len,stocks))==44
        vocab[unit]={"".join(p) for p in product(*stocks)}-{""}
        panels[unit]={}
    for key,views in lines():
        for unit,words in views.items():
            text="".join(words)
            ix=0;cuts=[]
            for w in words[:-1]:ix+=len(w);cuts.append(ix)
            result=segment(text,cuts,vocab[unit])
            ref=old[unit]["witness"]["cuts"][key]
            assert result["cost"]==len(set(ref)^set(cuts)) and result["first"]==ref
            assert (result["first"]==result["last"])==(result["count"]==1)
            for v in (result["first"],result["last"]):
                bounds=[0,*v,len(text)]
                assert all(text[a:b] in vocab[unit] for a,b in zip(bounds,bounds[1:]))
                assert len(set(v)^set(cuts))==result["cost"]
            panels[unit][key]=result
    summary={}
    for unit,rows in panels.items():
        assert len(rows)==483 and sum(r["cost"] for r in rows.values())==old[unit]["witness"]["upper"]
        summary[unit]=dict(lines=len(rows),unique=sum(r["count"]==1 for r in rows.values()),
           counts_histogram=dict(sorted(Counter(r["count"] for r in rows.values()).items())),
           panel_vectors=str(prod(r["count"] for r in rows.values())),
           offsets={k:sum(len(r[k]) for r in rows.values()) for k in ("always","optional","never")})
    raw=(json.dumps(dict(released_sha256=sha256(source).hexdigest(),summary=summary,lines=panels),
                    sort_keys=True,separators=(",",":"))+"\n").encode()
    out=base/"boundary_ambiguity.json"
    if out.exists(): assert out.read_bytes()==raw
    else:out.write_bytes(raw)
    print(summary)


if __name__=="__main__":run()
