"""Inventory safely cropped, manifest-eligible herbal illustrations without querying wording."""
from collections import Counter
from hashlib import sha256
import json
import sqlite3
from urllib.request import urlopen

from tools.f49_tally import ROOT, DATABASE, MANIFEST

CACHE = ROOT / "data/images/flower_palette_feasibility"
LOG = ROOT / "literature/notes/flower_palette_sources_2026-11-26.json"


def inventory():
    groups = json.loads(MANIFEST.read_bytes())
    canvases = json.loads((ROOT / "data/metadata/yale_canvases.json").read_bytes())["canvases"]
    with sqlite3.connect(DATABASE.as_uri()+"?mode=ro",uri=True) as db:
        for c in canvases:
            labels = c["label"].get("none",[])
            if len(labels)!=1:
                continue
            page="f"+labels[0]
            group=page[:-1]
            if group not in groups or not group[1:].isdigit() or not 1<=int(group[1:])<=56:
                continue
            meta=groups[group]
            if meta["split"] not in ("train","validation") or page not in meta["pages"]:
                continue
            rows=db.execute("""SELECT DISTINCT source_id,json_extract(record_json,'$.effective_variables.I'),
                json_extract(record_json,'$.effective_variables.H'),json_extract(record_json,'$.effective_variables.L')
                FROM loci WHERE folio_group=? AND split=? AND page=? AND source_id IN ('IT','ZL') AND locus_type='P0'""",
                (group,meta["split"],page)).fetchall()
            if len(rows)!=2 or not all(row[1]=="H" and row[2:] == rows[0][2:] for row in rows):
                continue
            w,h=c["width"],c["height"]
            # Use only the central painted field on individual canvases. No adjacent-leaf strip.
            left=w//8
            top=h//20
            region=f"{left},{top},{w-2*left},{h-2*top}"
            image,=c["images"]
            url=image["service"][0]["@id"]+f"/{region}/360,/0/default.jpg"
            yield dict(page=page,group=group,split=meta["split"],hand=rows[0][2],currier=rows[0][3],url=url)


def collect():
    CACHE.mkdir(exist_ok=True,parents=True)
    log=[]
    for case in inventory():
        path=CACHE/(case["page"]+".jpg")
        if not path.exists():
            with urlopen(case["url"],timeout=35) as resp:
                data=resp.read()
            if not data.startswith(b"\xff\xd8") or not data.endswith(b"\xff\xd9"):
                raise RuntimeError("Incomplete JPEG")
            path.write_bytes(data)
        log.append(dict(**case,sha256=sha256(path.read_bytes()).hexdigest()))
    data=(json.dumps(log,indent=2)+"\n").encode()
    if LOG.exists() and LOG.read_bytes()!=data:
        raise ValueError("Previous source bytes differ")
    LOG.write_bytes(data)
    print(len(log),Counter(v["split"] for v in log))


if __name__=="__main__":
    collect()
