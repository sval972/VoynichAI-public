"""Tally complete and one-missing-sign captions. Do not calculate a numerical value."""
from collections import Counter, defaultdict
import json
import re
from tools.f49_tally import connect, MANIFEST


def opportunity():
    scope = json.loads(MANIFEST.read_bytes())
    with connect() as db:
        marks = defaultdict(dict)
        for source,n,mark in db.execute("""SELECT source_id,json_extract(record_json,'$.locus_number'),
            json_extract(record_json,'$.text_without_comments') FROM loci WHERE folio_group='f49'
            AND page='f49v' AND split='validation' AND source_id IN ('IT','ZL') AND locus_type='L0'
            AND json_extract(record_json,'$.locus_number') IN (3,5,7,9,11)"""):
            marks[n][source] = mark
        fixed = {r["IT"] for r in marks.values() if r.get("IT")==r.get("ZL") and re.fullmatch("[a-z]",r["IT"])}
        output = {}
        for g in ("f71","f72","f73"):
            entry = scope[g]
            if entry["split"] not in ("train","validation"):
                raise ValueError("Ineligible group")
            caption = defaultdict(dict)
            for page,k,source,word in db.execute("""SELECT page,locus_id,source_id,
                json_extract(record_json,'$.text_without_comments') FROM loci WHERE folio_group=?
                AND split=? AND locus_type='Lz' AND source_id IN ('IT','ZL')""",(g,entry["split"])):
                if page not in entry["pages"]:
                    raise ValueError("Ineligible panel")
                caption[page,k][source] = word
            for page in sorted({k[0] for k in caption}):
                agreed = [r["IT"] for (p,_),r in caption.items() if p==page and len(r)==2 and
                          r["IT"]==r["ZL"] and re.fullmatch("[a-z]+",r["IT"])]
                remainders = [set(w)-fixed for w in agreed]
                one = Counter(next(iter(x)) for x in remainders if len(x)==1)
                output[page] = dict(agreed=len(agreed),complete=remainders.count(set()),one_missing_counts=sorted(one.values()))
    return len(fixed),output


if __name__=="__main__":
    print(json.dumps(opportunity(),indent=2))
