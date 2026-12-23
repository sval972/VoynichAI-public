"""Count page support for independently published plant terms, without looking at drawings."""
from collections import Counter, defaultdict
import json
import re
import sqlite3

from tools.caspari_anchor_opportunity import EXPOSED
from tools.f49_tally import DATABASE, MANIFEST

TERMS={"flower": {"shor","shory","sheor"},
       "without leaves":{"ypchol"}, "of leaves":{"ckholsy"}, "head":{"otchal"}}


def count():
    manifest=json.loads(MANIFEST.read_bytes())
    eligible=defaultdict(lambda: defaultdict(Counter))
    with sqlite3.connect(DATABASE.as_uri()+"?mode=ro",uri=True) as db:
        for group,entry in manifest.items():
            if entry["split"] not in ("train","validation") or group in EXPOSED:
                continue
            rows=defaultdict(dict)
            for page,num,kind,w,raw in db.execute(
                    """SELECT page,json_extract(record_json,'$.locus_number'),locus_type,source_id,record_json
                       FROM loci WHERE folio_group=? AND split=? AND source_id IN ('IT','ZL')
                       AND (locus_type='P0' OR locus_type LIKE 'L%')""",(group,entry["split"])):
                if page not in entry["pages"]:
                    raise ValueError("Nonmanifest page")
                r=json.loads(raw)
                if r["invalid_locus"]:
                    continue
                if kind=="P0":
                    if r["effective_variables"].get("H")!="1" or r["effective_variables"].get("I")!="H":
                        continue
                    if r["effective_variables"].get("L")!="A":
                        continue
                rows[page,num,kind][w]=r
            for (page,num,kind),r in rows.items():
                if set(r)!={"IT","ZL"}:
                    continue
                a,b=[r[k]["segments"] for k in ("IT","ZL")]
                if len(a)!=len(b) or (kind.startswith("L") and len(a)!=1):
                    continue
                c=eligible["herbal prose" if kind=="P0" else "single labels",entry["split"]][page]
                for i,(x,y) in enumerate(zip(a,b)):
                    if x!=y or not re.fullmatch("[a-z]+",x):
                        continue
                    if any(z["boundaries"][j]!="certain" for z in r.values() for j in (i-1,i)
                           if 0<=j<len(a)-1):
                        continue
                    c["slots"]+=1
                    for label,forms in TERMS.items():
                        c[label]+=int(x in forms)
    return eligible


if __name__=="__main__":
    for mode,by_page in sorted(count().items()):
        print(mode,"pages",len(by_page),"cases",sum(by_page.values(),Counter()),
              "positive page counts",{t:sum(c[t]>0 for c in by_page.values()) for t in TERMS})
