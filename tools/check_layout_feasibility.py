"""Independent checks of the personally checked repeat ceiling and metadata comparison bounds."""
import csv
import io
import json
import re
import sqlite3
from collections import Counter
from itertools import combinations
from pathlib import Path
from zipfile import ZipFile

from allen_page_snapshot import OUT, SOURCE, pages
from upper_room_synthetic import run as synthetic


def check_repeats():
    db=sqlite3.connect(Path("data/processed/corpus.sqlite3").resolve().as_uri()+"?mode=ro",uri=True)
    seen=Counter()
    witness=Counter()
    for page,(group,split) in pages().items():
        with ZipFile(SOURCE/(page+".zip")) as z:
            personal=[w for w in csv.DictReader(io.StringIO(z.read(page+"/words.tsv").decode()),delimiter="\t")
                      if w["trust"] in ("owner-answered","owner-traced")]
        for w in personal:
            loc=w["locus"]
            rank=int(w["word"])
            records={sid:json.loads(raw) for sid,raw in db.execute(
                "select source_id,record_json from loci where locus_id=? and page=? and folio_group=? and split=?",
                (loc,page,group,split)) if sid in ("ZL","IT")}
            r=records.get("ZL")
            if (not r or r["locus_type"] not in {"P0","P1"} or r["paragraph_start"] or r["paragraph_end"]
                    or rank<=1 or rank>=len(r["segments"])):
                continue
            for pos,letter in enumerate(w["reading"].split()):
                if letter in {"t","k","p","f"}:
                    key=re.match(r"f\d+",page)[0],w["reading"],pos
                    seen[key]+=1
                    it=records.get("IT")
                    if (it and rank<=len(it["segments"]) and
                        it["segments"][rank-1]==r["segments"][rank-1]=="".join(w["reading"].split())):
                        witness[key]+=1
    repeats=[(k[0],v) for k,v in seen.items() if v>=2]
    assert repeats==[("f111",2)] and all(v==1 for v in witness.values())
    return dict(interior_sites=sum(seen.values()),interior_repeat_sizes=repeats,
                same_ordinal_repeat_sets=sum(v>=2 for v in witness.values()))


def check_sheets():
    result=json.loads((OUT/"sheet_roster.json").read_bytes())
    summary=result["summary"]["VAL_query_TRAIN_mate/delta<=1/either"]
    choices=[(r["quire"],w) for r in result["roster"] for w in r["wrong"]
             if dict(zip(r["leaves"],r["split"]))[w["query"]]=="validation"
             and dict(zip(r["leaves"],r["split"]))[w["mate"]]=="train"]
    # An independently packed trial uses the query's whole sheet and the foil's whole sheet.
    def used(q,w):
        midpoint=w["query"]+w["mate"]
        return {(q,min(n,midpoint-n)) for n in (w["query"],w["foil"])}
    def disjoint(subset):
        return len(set().union(*(used(q,w) for q,w in subset)))==2*len(subset)
    k=next(n for n in range(len(choices),0,-1) if any(disjoint(s) for s in combinations(choices,n)))
    assert k==summary["disjoint_sheet_trials"]==7 and len(choices)==12
    return dict(original_split_trials=len(choices),max_sheet_disjoint=k)


if __name__=="__main__":
    assert synthetic()==json.loads((OUT/"synthetic.json").read_bytes())
    audit=dict(repeats=check_repeats(),sheets=check_sheets(),synthetic_replay=True)
    (OUT/"audit.json").write_text(json.dumps(audit,indent=2)+"\n",encoding="utf8")
