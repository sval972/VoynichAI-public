"""Freeze the searched historical library, before selection, with word and unit boundaries."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from tools.book_iv_known_key import inverse, lock
from tools.book_iv_source_pilot import OUT, Passage, cases, library

ROOT = Path("experiments/E2388_r02")
WITNESSES = {"GEN":"GEN", "EXO":"EXO", "AENEID":"AENEID", "BNF774":"PS", "BNF765":"PS"}


def serial(obj):
    return (json.dumps(obj,ensure_ascii=True,separators=(",",":"),sort_keys=True)+"\n").encode()


def read_catalog():
    raw=(ROOT/"catalog.jsonl").read_bytes()
    info=json.loads((ROOT/"catalog_manifest.json").read_bytes())
    if sha256(raw).hexdigest()!=info["sha256"]:
        raise ValueError("Wrong searched library")
    rows=[json.loads(line) for line in raw.splitlines()]
    return [Passage(witness,work+"/"+addr,words) for work,witness,addr,words in rows]


def main():
    records=library()
    catalog=[p for p in records if p.witness in WITNESSES]
    archived=json.loads((OUT/"pilot.json").read_bytes())
    assert Counter(p.witness for p in catalog)==archived["units"]
    rows=[(WITNESSES[p.witness],p.witness,p.address,p.words) for p in catalog]
    assert len({(w,a) for _,w,a,_ in rows})==len(catalog)==3549
    assert sum(len(p.body) for p in catalog)==276805
    raw=b"".join(map(serial,rows))
    details={}
    for witness in sorted(WITNESSES):
        group=[r for r in rows if r[1]==witness]
        details[witness]=dict(units=len(group),letters=sum(len(word) for _,_,_,words in group for word in words),
                              sha256=sha256(b"".join(map(serial,group))).hexdigest())
        assert details[witness]["letters"]==archived["letters"][witness]
    assert set(p.witness for p in records)-set(WITNESSES)=={"LEV","DOUAI182"}
    info=dict(sha256=sha256(raw).hexdigest(),witnesses=details,units=len(catalog),letters=276805,
              record="One ASCII compact JSON array per LF: [work,witness,original editorial address,normalized words]. Offset counts letters from zero within a single record.",
              passage="work/original editorial address; the two PS witnesses can share a passage, but remain separate offsets")
    (ROOT/"catalog.jsonl").write_bytes(raw)
    (ROOT/"catalog_manifest.json").write_bytes(serial(info))
    truth=json.loads((OUT/"development_truth.json").read_bytes())
    queries,regenerated=cases(records,[g["mask"] for g in truth if g["family"]=="present_gen"])
    assert regenerated==truth
    loaded=read_catalog()
    saved=json.loads((OUT/"oracle_prefix_lock.json").read_bytes())
    for q,g,expected in zip(queries,truth,saved,strict=True):
        row=lock(loaded,inverse(q["id"]),q["prefix"],min(3,g["mask"]["length"]))
        if row["address"]:
            row["address"]=row["address"].split("/",1)[1]
        if row["location"]:
            row["location"][1]=row["location"][1].split("/",1)[1]
        assert json.loads(serial(row))==expected
    print(info,len(saved),"unchanged exposed prefix locks")


if __name__=="__main__":
    main()
