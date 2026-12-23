"""Independently verify every offered call and grade digest from the small rehearsal."""
from collections import Counter,defaultdict
from hashlib import sha256
import json
from pathlib import Path


def audit():
    root=Path("results/preparation/phase1/fit_rehearsal")
    out=defaultdict(lambda:defaultdict(Counter))
    for rotation in range(2):
        blob=(root/f"calls_{rotation}.json").read_bytes()
        y=json.loads((root/f"result_{rotation}.json").read_bytes())
        assert sha256(blob).hexdigest()==y["hash"] and y["insufficient"]==0
        calls=json.loads(blob)
        assert len(calls)==len(y["rows"])==140
        used=set()
        for r in y["rows"]:
            m,f,i=r["mode"],r["family"],r["rep"]
            loc=sha256(f"trial|{rotation}|{f}|{i}".encode()).hexdigest()[:16]
            key=m+"/"+loc
            assert key not in used
            used.add(key)
            data=calls[key]
            assert set(data["calls"])=={"none",*data["measured"]}
            for removed,original in data["calls"].items():
                offered={a:v for a,v in data["measured"].items() if a!=removed}
                if any(s is None or data["bands"][a] is None for a,s in offered.items()):
                    assert original is None
                    continue
                wins=[a for a,(_,d) in offered.items() if d<=data["bands"][a]
                      and all(e[1]-d>.05 for b,e in offered.items() if a!=b)]
                assert wins==([] if original is None else [original])
            if f!="delete":
                assert r["present"]==data["calls"]["none"]
                out[m][f]["present_"+("refusal" if r["present"] is None else "correct" if r["present"]==f else "wrong")]+=1
            assert r["absent"]==data["calls"][f if f!="delete" else "none"]
            out[m][f]["absent_"+("refusal" if r["absent"] is None else "wrong")]+=1
            if f!="delete":
                out[m][f][("default" if i<5 else "alternative")+"_setting_exact"]+=int(r["truth"]==r["selected"])
        assert used==set(calls)
    return dict(tables=out,rotations=2,offers_checked=2*140*7)


if __name__=="__main__":
    result=audit()
    out=Path("results/preparation/phase1/fit_rehearsal/audit.json")
    data=(json.dumps(result,indent=2,sort_keys=True)+"\n").encode()
    if out.exists() and out.read_bytes()!=data:
        raise ValueError("audit discrepancy")
    out.write_bytes(data)
    print(result["offers_checked"])
