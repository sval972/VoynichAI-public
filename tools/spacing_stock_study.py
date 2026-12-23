"""One released E2392 calculation with complete local witnesses."""
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import sqlite3

from tools.spacing_stock_release import authorize
from tools.spacing_stock_frame import inventory,encode,OUT
from tools.spacing_stock_bounds import evaluate
from tools.spacing_stock_audit import audit
from tools.stock_r02_proof import strict


def run():
    gate=authorize()
    material,roster=inventory()
    assert encode(roster)==(OUT/"frame.json").read_bytes()
    base=Path("results/E2389/r02")
    evidence=json.loads((base/"evidence.json").read_bytes())
    result={}
    with sqlite3.connect((base/"ledger.sqlite").resolve().as_uri()+"?mode=ro",uri=True) as db:
        for unit,lines in material.items():
            panel="agreed_"+unit
            blob,=db.execute("SELECT certificate FROM attempts WHERE panel=? AND state='done'",(panel,)).fetchone()
            assert hashlib.sha256(blob).hexdigest()==evidence["panels"][panel]["certificate_sha256"]
            cert=json.loads(gzip.decompress(blob))
            assert strict(cert,panel,Counter(roster["views"][unit]["original_rank_counts"]))
            result[unit]={}
            for mode in ("witness","lattice"):
                out=evaluate(lines,cert,mode)
                audit(lines,cert["prices"],out,mode)
                result[unit][mode]=out
    path=OUT/"decision_evidence.json"
    raw=encode(dict(gate=gate,views=result))
    if path.exists(): assert raw==path.read_bytes()
    else:
        tmp=path.with_suffix(".partial")
        tmp.write_bytes(raw)
        tmp.replace(path)
    print({u:{m:[v["lower"],v["upper"]] for m,v in d.items()} for u,d in result.items()})


if __name__=="__main__":run()
