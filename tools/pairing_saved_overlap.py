"""Use the E2390 released result only. Never reconstruct offers."""
from hashlib import sha256
from pathlib import Path
import json


def overlap():
    base = Path("results/E2390")
    raw = (base/"result.json").read_bytes()
    assert sha256(raw).hexdigest()==json.loads((base/"audit.json").read_bytes())["result_sha256"]
    released = json.loads(raw)
    it,zl = (released[w]["observed"] for w in ("IT","ZL"))
    assert it["ties"][0]==zl["ties"][0]==0
    rows=[]
    for sheet in sorted(set(it["sheet_offers"])|set(zl["sheet_offers"])):
        a,b = [v["sheet_offers"].get(sheet,0) for v in (it,zl)]
        ca,cb = [int(v["sheet_correct"].get(sheet,[0])[0]) for v in (it,zl)]
        m = min(a,b)
        # Hypothetical maximum overlap. Allow each outcome marginal to occupy
        # shared cases anywhere within its own sheet's released counts.
        lo = max(0,cb-(b-m)) - min(m,ca)
        hi = min(m,cb) - max(0,ca-(a-m))
        rows.append(dict(sheet=sheet,IT=a,ZL=b,maximum=m,delta_if_max=[lo,hi]))
    return dict(sheets=rows,overlap=[0,sum(row["maximum"] for row in rows)],
                delta_correct_if_max=[sum(row["delta_if_max"][i] for row in rows) for i in (0,1)])


if __name__=="__main__":
    print(json.dumps(overlap(),indent=2))
