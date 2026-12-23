"""Extract only eligible coordinates, line widths and covariates for calibration design."""
from collections import Counter
import json
from pathlib import Path
import sqlite3
import re

from src.corpus.ivtff import BASIC_EVA
from src.statistics.marked_opener_returns import ordinary


ROOT = Path(__file__).resolve().parents[1]


def layout(db, manifest):
    allowed = [(g,p,entry["split"]) for g,entry in manifest.items() if entry["split"] in {"train","validation"}
               for p in entry["pages"]]
    db.execute("CREATE TEMP TABLE development(g,p,split,PRIMARY KEY(g,p,split))")
    db.executemany("INSERT INTO development VALUES(?,?,?)",allowed)
    db.row_factory = sqlite3.Row
    query = """
        SELECT l.source_id AS witness,d.g AS physical_group,d.p AS page,d.split,
               l.locus_id AS locator,json_extract(l.record_json,'$.locus_number') AS ordinal,
               json_extract(l.record_json,'$.paragraph_start') AS paragraph_start,
               json_extract(l.record_json,'$.paragraph_end') AS paragraph_end,
               json_extract(l.record_json,'$.page_variables.I') AS section,
               json_extract(l.record_json,'$.page_variables.H') AS hand_code,
               json_extract(l.record_json,'$.page_variables.L') AS currier,
               json_array_length(l.record_json,'$.strict_tokens') AS words
        FROM loci l JOIN development d ON (l.folio_group,l.page,l.split)=(d.g,d.p,d.split)
        WHERE l.source_id IN ('ZL','IT') AND l.eligible=1
          AND json_extract(l.record_json,'$.line_analysis_eligible')=1
        ORDER BY l.source_id,d.g,d.p,ordinal
    """
    rows = [dict(r) for r in db.execute(query)]
    if len({(r["witness"],r["locator"]) for r in rows})!=len(rows) or any(r["words"]<3 for r in rows):
        raise ValueError("Unexpected strict-line cohort")
    return rows


def opening_coordinates(db):
    """E2357 first-word policy on resumed groups. Export eligibility and coordinates only."""
    records = {}
    for item in db.execute("""
        SELECT l.record_json FROM loci l JOIN development d
          ON (l.folio_group,l.page,l.split)=(d.g,d.p,d.split)
        WHERE l.source_id IN ('ZL','IT') AND l.locus_type IN ('P0','P1')
    """):
        r=json.loads(item[0])
        if not ordinary(r):
            continue
        annotation=r["inline_annotations"]
        first=r["segments"][0] if r["segments"] else ""
        valid = (not set(r["flags"]).intersection(("drawing_interruption","truncated")) and
                 all(c in ("%","$") or re.fullmatch(r"@[A-Z]=.",c) for c in annotation) and
                 bool(BASIC_EVA.fullmatch(first)) and "." not in first and r["boundaries"][:1] in ([],["certain"]))
        key=(r["source_id"],r["page"],r["locus_number"])
        if key in records:
            raise ValueError("Ambiguous opening coordinate")
        records[key]=(r["folio_group"],"%" in annotation,"$" in annotation,len(first) if valid else 0)
    selected=[]
    for (w,p,i),(group,_,end,_) in sorted(records.items()):
        following=[records.get((w,p,i+j)) for j in (1,2,3)]
        if end and all(following) and not any(s[2] for s in following) and not any(s[1] for s in following[1:]):
            if all(s[3] for s in following):
                selected.append(dict(witness=w,physical_group=group,page=p,anchor=i,
                                     scoreable=following[0][3]>1))
    return selected


def prose_pages(db):
    """Supply page bounds and paragraph roles only. ZL takes precedence at a shared position."""
    records = {}
    for g,p,i,v,start,end in db.execute("""
        SELECT d.g,d.p,json_extract(l.record_json,'$.locus_number'),l.source_id,
               json_extract(l.record_json,'$.paragraph_start'),json_extract(l.record_json,'$.paragraph_end')
          FROM loci l JOIN development d ON (l.folio_group,l.page,l.split)=(d.g,d.p,d.split)
         WHERE l.source_id IN ('ZL','IT') AND l.locus_type IN ('P0','P1')
         ORDER BY l.source_id
    """):
        if type(i) is not int or i<1:
            raise ValueError("Invalid numeric line coordinate")
        records[g,p,i]=(v,bool(start),bool(end))
    by_page={}
    for (g,p,i),(_,start,end) in sorted(records.items()):
        page=by_page.setdefault(p,dict(group=g,page=p,maximum=0,starts=[],ends=[]))
        page["maximum"]=max(page["maximum"],i)
        if start:
            page["starts"].append(i)
        if end:
            page["ends"].append(i)
    return list(by_page.values())


if __name__ == "__main__":
    m = json.loads((ROOT/"data/metadata/folio_split.json").read_bytes())
    assert Counter(r["split"] for r in m.values())=={"train":47,"validation":28,"test":26}
    with sqlite3.connect((ROOT/"data/processed/corpus.sqlite3").as_uri()+"?mode=ro",uri=True) as db:
        rows = layout(db,m)
        openings = opening_coordinates(db)
        pages = prose_pages(db)
    folder = ROOT/"results/E2359/calibration_design"
    folder.mkdir(parents=True,exist_ok=True)
    (folder/"layout.jsonl").write_bytes(b"".join((json.dumps(r,sort_keys=True)+"\n").encode() for r in rows))
    (folder/"opening_coordinates.jsonl").write_bytes(b"".join((json.dumps(r,sort_keys=True)+"\n").encode() for r in openings))
    (folder/"prose_pages.jsonl").write_bytes(b"".join((json.dumps(r,sort_keys=True)+"\n").encode() for r in pages))
    for witness in ("ZL","IT"):
        subset = [r for r in rows if r["witness"]==witness]
        print(witness,len(subset),sum(r["words"] for r in subset),len({r["physical_group"] for r in subset}))
        usable=[r for r in openings if r["witness"]==witness and r["scoreable"]]
        print("opening triples",len(usable),"groups",len({r["physical_group"] for r in usable}))
