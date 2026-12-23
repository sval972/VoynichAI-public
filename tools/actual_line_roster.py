"""Freeze the prior known-stratum addresses and both published historic mock geometries."""
import hashlib
import json
from pathlib import Path
from collections import Counter
from tools import separated_line_capacity as s

OUT=Path("results/preparation/phase1/actual_line_geometry")
OLD=s.OUT
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def put(path,v):
    raw=json.dumps(v,sort_keys=True,indent=1).encode()+b"\n"
    if path.exists():assert raw==path.read_bytes()
    else:
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open("xb") as f:f.write(raw)

def main():
    previous=json.loads(OLD.read_bytes())
    with s.prior.connection() as db:
        pages,layout,widths,_=s.eligible_rows(db)
    rows=[]
    for (w,l),r in sorted(layout.items()):
        page=pages[r["page"]];key=s.stratum(r,page)
        if key:
            rows.append(dict(witness=w,locator=l,page=r["page"],group=r["physical_group"],sheet=page["sheet"],
                       split=r["split"],words=r["words"],stratum=key,measured=widths.get((w,l))))
    assert Counter((r["witness"],bool(r["measured"])) for r in rows)=={("IT",False):75,("ZL",False):23,("IT",True):88,("ZL",True):23}
    geoms={u:[[r[2] for r in role] for role in previous["IT/"+u]["strata"]["1/A/H"]["witness"]] for u in ("EVA","STA")}
    assert all([sum(role) for role in rs]==[480,144,144] and min(map(min,rs))>=3 for rs in geoms.values())
    put(OUT/"roster.json",dict(prior=sha(OLD),rows=rows))
    put(OUT/"practice_geometry.json",geoms)

if __name__=="__main__":main()
