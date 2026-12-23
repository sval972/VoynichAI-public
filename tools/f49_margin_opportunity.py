"""Bound f49v literal incipit agreement without retrieving a single aligned pair."""
from collections import Counter
import json
import re
import sqlite3

from tools.gallows_word_frames import DATABASE, MANIFEST


def initial(word):
    if word is None:
        return None
    m=re.match(r"c[ktpf]h|ch|sh|[a-z]",word)
    return m[0] if m else None


def counts(db,witness,role,first=1,last=26):
    if witness not in {"ZL","IT"} or role not in {"L0","P0"}:
        raise ValueError("Outside f49v screen")
    db.create_function("opening_unit",1,initial)
    expr=("json_extract(record_json,'$.text_without_comments')" if role=="L0"
          else "opening_unit(json_extract(record_json,'$.segments[0]'))")
    # Only a histogram is returned from the database. Coordinates and ordered words stay hidden.
    sql=f"""SELECT {expr} AS glyph, count(*) FROM loci WHERE source_id=? AND page='f49v'
            AND folio_group='f49' AND split='validation' AND locus_type=?
            AND CAST((json_extract(record_json,'$.locus_number')+1)/2 AS INTEGER) BETWEEN ? AND ?
            GROUP BY glyph"""
    raw=dict(db.execute(sql,(witness,role,first,last)))
    if sum(raw.values())!=last-first+1:
        raise ValueError("Unexpected row count")
    return Counter({k:n for k,n in raw.items() if k and re.fullmatch(r"c[ktpf]h|ch|sh|[a-z]",k)})


def screen():
    manifest=json.loads(MANIFEST.read_bytes())["f49"]
    if manifest["split"]!="validation" or "f49v" not in manifest["pages"]:
        raise ValueError("Ineligible group")
    with sqlite3.connect(DATABASE.as_uri()+"?mode=ro",uri=True) as db:
        result={}
        for w in ("ZL","IT"):
            m,b=(counts(db,w,role) for role in ("L0","P0"))
            best=sum((m&b).values())
            within=[]
            for first,last in [(2,13),(15,17),(19,26)]:
                sides=[counts(db,w,t,first,last) for t in ("L0","P0")]
                within.append(sum((sides[0]&sides[1]).values()))
            result[w]=dict(margin_readable=m.total(),openings_readable=b.total(),best_readable=best,
                           upper_with_missing=min(26,best+52-m.total()-b.total()),
                           random_expected_readable=sum(n*b[k] for k,n in m.items())/26,
                           shared_forms=len(set(m)&set(b)), paragraph_noninitial_upper=within)
    return result


if __name__=="__main__":
    print(json.dumps(screen(),indent=1))
