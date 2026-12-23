"""Count agreed word types and leaf support without deriving candidate roots."""
from collections import defaultdict
import json
import re
import sqlite3
from tools.f49_tally import DATABASE, MANIFEST
from tools.second_sign_opportunity import mask, valid_words


def agreed_words():
    scope = json.loads(MANIFEST.read_bytes())
    with sqlite3.connect(DATABASE.as_uri()+"?mode=ro",uri=True) as db:
        for group,entry in scope.items():
            if entry["split"]!="validation" or not re.fullmatch(r"f\d+",group) or int(group[1:])>56:
                continue
            by_line = defaultdict(dict)
            for page,line,witness,raw in db.execute(
                """SELECT page,json_extract(record_json,'$.locus_number'),source_id,record_json
                FROM loci WHERE folio_group=? AND split='validation' AND locus_type='P0' AND source_id IN ('ZL','IT')""",
                (group,)):
                if page not in entry["pages"]:
                    raise ValueError("Scope disagreement")
                words = valid_words(json.loads(raw))
                if words:
                    if witness in by_line[page,int(line)]:
                        raise ValueError("Duplicate locus")
                    by_line[page,int(line)][witness] = words
            for (page,line),readings in sorted(by_line.items()):
                if set(readings)!={"IT","ZL"} or len(readings["IT"])!=len(readings["ZL"]):
                    continue
                for rank,(a,b) in enumerate(zip(readings["IT"],readings["ZL"],strict=True)):
                    if a==b and mask(a):
                        yield group,page,line,rank,a


def availability():
    leaves = defaultdict(list)
    for group,_,_,_,word in agreed_words():
        leaves[group].append(word)
    roster = sorted(leaves)
    panels = [("full",roster)] + [(g,[other for other in roster if other!=g]) for g in roster]
    return {name:dict(tokens=sum(len(leaves[g]) for g in keep),
                      types=len({w for g in keep for w in leaves[g]}))
            for name,keep in panels}


if __name__=="__main__":
    print(json.dumps(availability(),indent=2))
