"""Count independent marginal-symbol opportunities on two eligible pages without retrieving prose."""
from collections import Counter
import json
import re
import sqlite3

from tools.gallows_word_frames import DATABASE, MANIFEST


def record_counts(db, group, page, split):
    where = " FROM loci WHERE folio_group=? AND page=? AND split=? AND source_id=?"
    margin = {}
    coverage = {}
    for w in ("IT", "ZL", "FG", "CD", "GC"):
        args = group, page, split, w
        coverage[w] = dict(db.execute("SELECT locus_type,count(*)"+where+" GROUP BY locus_type",args))
        if w in ("IT","ZL"):
            margin[w] = dict(db.execute(
                "SELECT locus_id,json_extract(record_json,'$.text_without_comments')"+where+
                " AND locus_type='L0'",args))
    if margin["IT"].keys() != margin["ZL"].keys():
        raise ValueError("Mismatched marginal locations")
    agreed = Counter(a for key,a in margin["IT"].items()
                     if a == margin["ZL"][key] and re.fullmatch("[a-z]",a))
    return coverage, agreed


def main():
    manifest = json.loads(MANIFEST.read_bytes())
    result = {}
    with sqlite3.connect(DATABASE.as_uri()+"?mode=ro",uri=True) as db:
        for g,p,split in (("f49","f49v","validation"),("f76","f76r","train")):
            if manifest[g]["split"] != split or p not in manifest[g]["pages"]:
                raise ValueError("Unexpected physical scope")
            result[g] = record_counts(db,g,p,split)
    first,second = result["f49"][1],result["f76"][1]
    # Supply counts only. No prospective association with a body word is evaluated.
    print(json.dumps(dict(coverage={g:v[0] for g,v in result.items()},
                          agreed={g:sum(v[1].values()) for g,v in result.items()},
                          shared_types=len(first.keys() & second.keys()),
                          shared_locations_on_f76=sum(n for s,n in second.items() if first[s]),
                          repeat_supported_types=sum(first[s]>=2 for s in second),
                          repeat_supported_locations_on_f76=sum(n for s,n in second.items() if first[s]>=2)),
                     indent=2))


if __name__ == "__main__":
    main()
