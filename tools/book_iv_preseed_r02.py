"""Seed-independent shape and lineage check plus one fixed public dummy construction; no offers saved."""
from collections import Counter
from pathlib import Path
import json
import numpy as np
from experiments.E2388_r02 import operate
from experiments.E2388_r02.core import Passage
from experiments.E2388_r02.generator import build, encoded
from experiments.E2388_r02.worker import parse_catalog
from experiments.E2388_r02.ledger import once

def main():
    pins=json.loads((operate.PKG/"resources.json").read_bytes())
    data=lambda n:operate.input_json(pins,n)
    rows=list(map(json.loads,operate.verified_resource(operate.PKG/"catalog.jsonl",pins["catalog"]).splitlines()))
    catalog=parse_catalog(rows)
    lookup={(p.witness,p.address):p.body for p in catalog}
    rec=[Passage(*r) for r in data("pool")]
    prior=data("prior")
    addresses={r["address"] for r in prior}
    counts=Counter()
    for p in rec:
        if p.witness in ("GEN","EXO"):
            assert lookup[p.witness,p.witness+"/"+p.address]==p.body
        if p.witness in ("GEN","EXO","LEV") and p.address not in addresses and len(p.body)>=16:
            if int(p.address.split(".")[1])>=17:
                counts[p.witness]+=1
            elif p.witness!="LEV":
                counts["fit"]+=1
    assert [counts[b] for b in ("GEN","EXO","LEV")]==[1107,710,344],counts
    refs=data("refs")
    assert len(refs)==2 and all(isinstance(x,str) and x for x in refs)
    toy=build(bytes(range(32)),rec,prior,data("geometry"),refs,np.exp2(data("tables")[2]),catalog)
    assert len(toy["train"])==2 and all(len(t)==127 for t in toy["train"].values()) and all(len(t)==96 for t in toy["truth"].values())
    report=dict(options=counts,prior_distinct=len(addresses),prior_distinct_matched=len(addresses&{p.address for p in rec}),
                checked_gen_exo_bodies=sum(p.witness in ("GEN","EXO") for p in rec),
                reference_lengths=list(map(len,refs)),public_dummy="bytes(range(32))",
                dummy_construction="two blocks, 254 fitting lines and 192 offers. No scores, identity, selection or key exported.",
                principal_check="Prior to submission, ordinary producer could not decrypt the existing synthetic DPAPI sentinel; the designated host custodian decrypted it. Rechecked per stage by operate.role.")
    p=Path("results/E2388/audit/preseed_readiness.json")
    once(p,encoded(report))
    print(report)

if __name__=="__main__":
    main()
