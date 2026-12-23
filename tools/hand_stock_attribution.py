"""Davis Table 1 parser, scoped exceptions, and reviewable aggregate attribution evidence."""
from collections import Counter
from hashlib import sha256
import json,re
from pathlib import Path

BASE=Path("results/E2393")
ARTICLE=Path("literature/raw/LR027/text_pages_v1.json")
SCOPES=BASE/"source_scopes.json"
ORIGINAL=BASE/"hand_frame.json"
EVIDENCE=BASE/"attribution_rows_r02.json"
SAFE=BASE/"eligible_attributions_r02.json"
ROW=re.compile(r"(?:(?:Botanical|Balneology|Rose|Recipes|\[unknown\])\s+)?(?:(\d+)\s+)?(\d+)(?:[–-](\d+))?\s+(lacking|[1-5](?:(?:/|,\s*)[1-5])?)(\s*(?:\([^()]*\)\s*)*)")

def parse_table(article):
    rows=[]
    for page in (18,19):
        content=next(r["text"] for r in article if r["PDF_page"]==page)
        assert (page==19 or "Table 1." in content) and content.count("(for mixed quires)")==1
        body=content.split("(for mixed quires)")[1].strip().splitlines()
        # Retain multiline section headings and the trailing two-line final note.
        pending=[]
        for line in body:
            clean=" ".join(line.split())
            if not clean:continue
            pending.append(clean)
            if clean in {"Zodiac/","Astronomy","Botanical/","Recipes","Starred","paragraphs"}:continue
            joined=" ".join(pending)
            if joined.count("(")>joined.count(")"):continue
            value=re.sub(r"^(?:Zodiac/ Astronomy|Botanical/ Recipes|Starred paragraphs) ","",joined)
            m=ROW.fullmatch(value)
            if not m:raise ValueError(f"Unrecognized Table 1 row on PDF page {page}: {joined}")
            quire,first,last,label,note=m.groups()
            rows.append(dict(pdf=page,printed=page+159,row=len(rows)+1,source=joined,
                first=int(first),last=int(last or first),label=label,note=note.strip()))
            pending=[]
        assert not pending
    all_folios=[n for r in rows for n in range(r["first"],r["last"]+1)]
    assert len(set(all_folios))==len(all_folios)
    return rows

def attr(row,page,scopes):
    n=int(re.match(r"f(\d+)",page)[1])
    if row["label"] not in list("12345"):return None
    if row["note"] and row["note"] not in scopes["notes"]:return None
    if row["note"] and n in scopes["notes"][row["note"]]["absent"]:return None
    for exception in scopes["exceptions"]:
        if n in exception["folios"] or page in exception["pages"]:return None
    return row["label"]

def build():
    source=json.loads(ARTICLE.read_bytes());rows=parse_table(source)
    scopes=json.loads(SCOPES.read_bytes())
    original=json.loads(ORIGINAL.read_bytes())
    lines=json.loads(Path("results/E2392/frame.json").read_bytes())["lines"]
    approved={}
    for r in rows:r["eligible_panels"]=[]
    for p in sorted(original["by_page"]):
        n=int(re.match(r"f(\d+)",p)[1])
        hit=[r for r in rows if r["first"]<=n<=r["last"]]
        assert len(hit)==1
        row=hit[0];row["eligible_panels"].append(p)
        attributed=attr(row,p,scopes)
        allen=original["by_page"][p]["page_hand"]
        assigned=attributed if attributed==allen else None
        roster=[k for k in original["hands"] if k.split("/")[0]==p]
        approved[p]=dict(hand=assigned,allen=allen,row=row["row"],printed_page=row["printed"],
            note_effect="scoped elsewhere" if row["note"] else "no note",
            lines=len(roster),occurrences=sum(1+len(lines[k]["raw"]["IT"]) for k in roster))
    differences={p:rec for p,rec in approved.items() if rec["hand"]!=original["by_page"][p]["hand"]}
    assert not differences,differences
    for hand in "12345":
        counts=original["totals"][hand];subset=[r for r in approved.values() if r["hand"]==hand]
        assert (counts["lines"],counts["occurrences"])==(sum(r["lines"] for r in subset),sum(r["occurrences"] for r in subset))
    return {"rows":rows,"scopes":scopes}, {"panels":approved,"source":"Davis (2020), Table 1, printed pp. 177–178; prose pp. 174–176 and 179.","prose_exception_intersections":0,"remaining_discrepancies":differences}

if __name__=="__main__":
    full,safe=build()
    for path,data in ((EVIDENCE,full),(SAFE,safe)):
        raw=(json.dumps(data,sort_keys=True,indent=2)+"\n").encode()
        if path.exists():assert path.read_bytes()==raw
        else:path.write_bytes(raw)
    print(len(full["rows"]),len(safe["panels"]),"verified")
