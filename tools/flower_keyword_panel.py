"""Build word-presence pairs without loading any Voynich picture."""
from collections import Counter,defaultdict
from functools import lru_cache
import json
import re
import sqlite3
from tools.caspari_anchor_opportunity import EXPOSED
from tools.caspari_plant_opportunity import TERMS
from tools.f49_tally import DATABASE, MANIFEST


ALT={"chor","chory","cheor"}


def page_flags():
    """Record separate 44-word windows and compare only their within-page indicators."""
    manifest=json.loads(MANIFEST.read_bytes())
    out={}
    with sqlite3.connect(DATABASE.as_uri()+"?mode=ro",uri=True) as db:
        for g,entry in manifest.items():
            if entry["split"] not in ("train","validation") or g in EXPOSED or not re.fullmatch(r"f\d+",g):
                continue
            num=int(g[1:])
            if not 1<=num<=56:
                continue
            pages=defaultdict(lambda:defaultdict(list))
            for page,line,w,raw in db.execute(
                """SELECT page,CAST(json_extract(record_json,'$.locus_number') AS INTEGER),source_id,record_json
                   FROM loci WHERE folio_group=? AND split=? AND source_id IN ('IT','ZL') AND locus_type='P0'
                   ORDER BY CAST(json_extract(record_json,'$.locus_number') AS INTEGER)""",
                (g,entry["split"])):
                if page not in entry["pages"]:
                    raise ValueError("Invalid page")
                z=json.loads(raw)
                v=z["effective_variables"]
                if z["invalid_locus"] or (v.get("H"),v.get("L"),v.get("I"))!=("1","A","H"):
                    continue
                for i,x in enumerate(z["segments"]):
                    if not re.fullmatch("[a-z]+",x):
                        continue
                    if any(z["boundaries"][j]!="certain" for j in (i-1,i) if 0<=j<len(z["boundaries"])):
                        continue
                    pages[page][w].append((line,x in TERMS["flower"],x in ALT))
            for p,by_witness in pages.items():
                if set(by_witness)!={"IT","ZL"} or min(map(len,by_witness.values()))<44:
                    continue
                flags=[]
                for col in (1,2):
                    a,b=[{row[0] for row in by_witness[w][:44] if row[col]} for w in ("IT","ZL")]
                    flags.append(1 if a&b else (0 if not (a|b) else None))
                if None not in flags:
                    out[p]=(entry["split"],(num-1)//8+1,g,flags[0],min(map(len,by_witness.values())),flags[1])
    return out


def paired(pages, match_foil=True):
    groups=defaultdict(list)
    for p,(s,q,g,h,n,foil) in pages.items():
        groups[s,q].append((p,g,h,n,foil))
    pairs=[]
    for scope,rows in sorted(groups.items()):
        by_leaf=sorted({g for _,g,_,_,_ in rows})
        options=defaultdict(list)
        for a,g,u,n,fa in rows:
            for b,k,v,m,fb in rows:
                if not u or v or (match_foil and fa!=fb):continue
                ids=tuple(sorted({g,k}))
                options[ids[0]].append((a,b,ids,n,m))
        @lru_cache(None)
        def best(remaining):
            if not remaining:return (0,0,0,())
            first=remaining[0]
            result=best(remaining[1:])
            for a,b,ids,n,m in options[first]:
                if not set(ids)<=set(remaining):continue
                count,same,total,names=best(tuple(v for v in remaining if v not in ids))
                trial=(count+1,same+int(len(ids)==1),total-abs(n-m),tuple(sorted(names+((a,b),))))
                if trial>result:result=trial
            return result
        pairs.extend((scope,a,b) for a,b in best(tuple(by_leaf))[3])
    return pairs


if __name__=="__main__":
    pages=page_flags()
    for split in ("train","validation"):
        print(split,"positive and negative side counts",Counter(bool(v[3]) for v in pages.values() if v[0]==split))
    pairs=paired(pages)
    print("disjoint pairs by split and quire",dict(Counter(s for s,a,b in pairs)))
    print("same-leaf pairs",sum(pages[a][2]==pages[b][2] for _,a,b in pairs))
