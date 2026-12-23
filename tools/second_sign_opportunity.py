"""Return row lengths and missing-position masks only. No extracted sign or sequence scores."""
import json
import re
import sqlite3
from tools.f49_tally import DATABASE, MANIFEST

UNIT = re.compile(r"c[ktpf]h|ch|sh|[a-z]")


def valid_words(record):
    flags = set(record["flags"] + record["line_analysis_exclusions"])
    if record["invalid_locus"] or flags & {"drawing_interruption", "truncated","linked_fragment"}:
        return None
    if record["effective_variables"].get("I") != "H" or record["effective_variables"].get("H") != "1":
        return None
    if "uncertain" in record["boundaries"] or len(record["segments"]) < 4:
        return None
    return record["segments"]


def mask(word):
    units = UNIT.findall(word)
    return len(units)>=2 and "".join(units)==word


def opportunity():
    groups = json.loads(MANIFEST.read_bytes())
    rows = []
    with sqlite3.connect(DATABASE.as_uri()+"?mode=ro",uri=True) as db:
        for group, entry in groups.items():
            if entry["split"] not in ("train","validation") or not re.fullmatch(r"f\d+",group) or int(group[1:])>56:
                continue
            paired = {}
            for page, line, witness, raw in db.execute(
                """SELECT page,json_extract(record_json,'$.locus_number'),source_id,record_json
                   FROM loci WHERE folio_group=? AND split=? AND locus_type='P0' AND source_id IN ('ZL','IT')""",
                (group,entry["split"])):
                if page not in entry["pages"]:
                    raise ValueError("Scope mismatch")
                words = valid_words(json.loads(raw))
                if words:
                    paired.setdefault((page,int(line)),{})[witness] = list(map(mask,words))
            for (page,line), by_reading in sorted(paired.items()):
                if set(by_reading)!={"ZL","IT"} or len(by_reading["ZL"]) != len(by_reading["IT"]):
                    continue
                positions = [a and b for a,b in zip(by_reading["ZL"],by_reading["IT"])]
                rows.append((entry["split"],group,page,line,positions))
    return rows


if __name__=="__main__":
    rows = opportunity()
    for name in ("train","validation"):
        sub = [r for r in rows if r[0]==name]
        print(name,len(set(r[1] for r in sub)),len(sub),sum(len(r[4]) for r in sub),
              sum(sum(r[4]) for r in sub),sum(sum(all(r[4][i:i+3]) for i in range(len(r[4])-2)) for r in sub))
