"""Cross the two released reference distances and adequacy bands on the same book."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

ROOT=Path("results/preparation/phase1/fit_rehearsal")


def decision(data, limit, removed):
    options=sorted((v[1],f) for f,v in data["measured"].items() if f!=removed)
    (distance,receiver),(second,_)=options[:2]
    threshold=limit[receiver]
    lead=second-distance
    return dict(receiver=receiver,distance=distance,limit=threshold,lead=lead,
                call=receiver if distance<=threshold and lead>.05 else None)


def crossing():
    changes=[]
    counts=Counter()
    for i in range(2):
        raw=(ROOT/f"calls_{i}.json").read_bytes()
        grade=json.loads((ROOT/f"result_{i}.json").read_bytes())
        assert sha256(raw).hexdigest()==grade["hash"]
        calls=json.loads(raw)
        for record in grade["rows"]:
            if record["mode"]!="default":
                continue
            f,rep=record["family"],record["rep"]
            ident=sha256(f"trial|{i}|{f}|{rep}".encode()).hexdigest()[:16]
            methods={m:calls[f"{m}/{ident}"] for m in ("default","fitted")}
            for removed in methods["default"]["calls"]:
                cell={}
                for a in methods:
                    for b in methods:
                        key=a+"_"+b
                        result=decision(methods[a],methods[b]["bands"],removed)
                        cell[key]=result
                        if a==b:
                            assert result["call"]==methods[a]["calls"][removed]
                        state="abstain" if not result["call"] else ("correct" if result["call"]==f else "wrong")
                        counts["/".join((str(i),key,f,removed,state))]+=1
                x,y=cell["default_default"]["call"],cell["fitted_fitted"]["call"]
                if x!=y:
                    changes.append(dict(work=grade["works"][-1],family=f,rep=rep,removed=removed,cells=cell))
    return dict(counts=counts,changes=changes)


if __name__=="__main__":
    out=crossing()
    path=ROOT/"band_cross.json"
    raw=(json.dumps(out,sort_keys=True,indent=2)+"\n").encode()
    if path.exists():
        assert path.read_bytes()==raw
    else:
        path.write_bytes(raw)
    for r in out["changes"]:
        if r["removed"] not in (r["family"],"none"):continue
        c=r["cells"]
        print(r["work"],r["family"],r["rep"],r["removed"],
              [(c[k]["call"],round(c[k]["distance"],4),round(c[k]["limit"],4),round(c[k]["lead"],4))
               for k in ("default_default","default_fitted","fitted_default","fitted_fitted")])
