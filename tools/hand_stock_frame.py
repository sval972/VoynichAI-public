"""Outcome-free assignment of E2392 locators to Davis Table 1. No word retrieval."""
from collections import Counter,defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re

FRAME=Path("results/E2392/frame.json")
TABLE=Path("literature/raw/LR027/text_pages_v1.json")
INDEX=Path("tmp/allen_20261130/index.json")
OUT=Path("results/E2393/hand_frame.json")


def build():
    old=json.loads(FRAME.read_bytes())
    original={k:v for k,v in old["lines"].items() if isinstance(v.get("raw"),dict)}
    assert len(original)==483
    panels={k.split("/")[0] for k in original}
    folio=lambda p:int(re.fullmatch(r"f(\d+)[rv]\d*",p)[1])
    allowed={folio(p) for p in panels}
    attrs=defaultdict(set)
    sources={}
    # Table 1 in the deposited article, PDF pages 18-19. Exceptions on
    # ineligible leaves never extend to adjacent pages. Mixed ranges remain out.
    for p in json.loads(TABLE.read_bytes()):
        if p["PDF_page"] not in (18,19):continue
        for line in p["text"].splitlines():
            match=re.search(r"(?:^|\s)(\d+)(?:[–-](\d+))?\s+([1-5](?:,\s*[1-5])?)(?:\s*\(.*)?\s*$",line)
            if not match:continue
            start,end,h=match.groups()
            for n in allowed & set(range(int(start),int(end or start)+1)):
                attrs[n].add(h)
                sources[n]=dict(pdf_page=p["PDF_page"],folio_range=[int(start),int(end or start)])
    pagehand={r["page"]:r["hand"] for r in json.loads(INDEX.read_bytes())["pages"] if r["page"] in panels}
    assert pagehand.keys()==panels
    by_page={}
    for page in sorted(panels):
        n=folio(page)
        labels=sorted(attrs[n])
        if len(labels)!=1 or labels[0] not in list("12345"):
            status="mixed, missing or uncertain printed assignment"
        elif labels[0]!=pagehand[page]: status="disagreement with page metadata"
        else:status="assigned"
        by_page[page]=dict(table=labels,page_hand=pagehand[page],source=sources.get(n),
                           status=status,hand=labels[0] if status=="assigned" else None)
    rows={k:by_page[k.split("/")[0]]["hand"] for k in sorted(original)}
    totals={}
    for h in [*"12345",None]:
        ids=[k for k,v in rows.items() if v==h]
        pages={k.split("/")[0] for k in ids}
        totals[str(h)]=dict(lines=len(ids),pages=len(pages),folios=len({folio(p) for p in pages}),
                            occurrences=sum(len(original[k]["raw"]["IT"])+1 for k in ids))
    return dict(by_page=by_page,hands=rows,totals=totals,inputs={str(p):sha256(p.read_bytes()).hexdigest() for p in (TABLE,INDEX,FRAME)})


if __name__=="__main__":
    data=build();raw=(json.dumps(data,sort_keys=True,indent=2)+"\n").encode()
    OUT.parent.mkdir(exist_ok=True)
    if OUT.exists(): assert OUT.read_bytes()==raw
    else: OUT.write_bytes(raw)
    print(data["totals"])
    print([(p,r["table"],r["page_hand"]) for p,r in data["by_page"].items() if r["hand"] is None])
