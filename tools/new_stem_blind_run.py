"""Evaluate one independently renamed fit/offer block at a time."""
import hashlib
import json
from pathlib import Path
from tools.new_stem_predict import fit, predict


def run():
    out=Path("results/feasibility/new_stem_expansion")
    hashes=json.loads((out/"lexical_preflight.json").read_bytes())["payload_sha256"]
    calls={}
    for name,expected in sorted(hashes.items()):
        raw=(Path("tmp/new_stem_lexical_blind")/(name+".json")).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==expected
        block=json.loads(raw)
        assert block["id"]==name and set(block)=={"id","fit","queries"}
        model=fit(block["fit"])
        calls[name]={}
        for query in block["queries"]:
            assert set(query)=={"id","word","offer"} and query["id"] not in calls[name]
            calls[name][query["id"]]=predict(model,query["word"],query["offer"])
    raw=(json.dumps(calls,sort_keys=True,indent=2)+"\n").encode()
    p=out/"lexical_calls.json"
    if p.exists():assert p.read_bytes()==raw
    else:
        with p.open("xb") as f:f.write(raw)
    print(hashlib.sha256(raw).hexdigest(),len(calls),"blocks")


if __name__=="__main__":run()
