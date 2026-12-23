"""Freeze eligible faces and structural line counts before dictionary fitting."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import json

from tools.conjugate_evaluation_inventory import SPANS
from tools.sheet_coverage_frame import SOURCE, connection

OUT = Path("results/E2389")
WHERE = "page=? AND folio_group=? AND split=? AND source_id IN ('IT','ZL') AND locus_type IN ('P0','P1')"


def pages():
    manifest = json.loads(SOURCE.read_bytes())
    roster = []
    for quire, (a,b) in SPANS.items():
        for n in range(a,(a+b)//2+1):
            pair = [n,a+b-n]
            if set(pair) & {66,99,115}:
                continue
            groups = ["f"+str(i) for i in pair]
            if not all(manifest.get(g,{}).get("split") in {"train","validation"} for g in groups):
                continue
            for group in groups:
                for page in manifest[group]["pages"]:
                    roster.append((quire,n,group,page,manifest[group]["split"]))
    return roster


def frame():
    roster = pages()
    totals = Counter()
    digest = sha256()
    with connection() as db:
        db.create_function("binding", 1, lambda data:sha256(data).hexdigest())
        for _,_,group,page,split in roster:
            lines = defaultdict(lambda:defaultdict(list))
            for loc,w,usable,slots,strict,binding in db.execute(
                "SELECT locus_id,source_id,eligible AND json_extract(record_json,'$.line_analysis_eligible'),"
                "json_array_length(record_json,'$.segments'),json_array_length(record_json,'$.strict_tokens'),"
                "binding(CAST(record_json AS BLOB)) FROM loci WHERE "+WHERE+" ORDER BY locus_id,source_id,transcriber",
                (page,group,split)):
                lines[loc][w].append((slots,usable and slots==strict))
                digest.update(json.dumps([page,loc,w,binding],separators=(",",":")).encode()+b"\n")
            for arms in lines.values():
                den = max(p[0] for rows in arms.values() for p in rows)
                totals["union_slots"] += den
                totals["union_lines"] += 1
                if all(len(arms[w])==1 and arms[w][0]==(den,True) for w in ("IT","ZL")):
                    totals["paired_slots"] += den
                    totals["paired_lines"] += 1
    return dict(pages=roster, counts=totals, binding=digest.hexdigest(),
                manifest_sha256=sha256(SOURCE.read_bytes()).hexdigest())


if __name__=="__main__":
    OUT.mkdir(exist_ok=True)
    data = frame()
    raw = (json.dumps(data,indent=2)+"\n").encode()
    path = OUT/"frame.json"
    if path.exists():
        assert path.read_bytes()==raw
    else:
        path.write_bytes(raw)
    print(data["counts"],len(data["pages"]))
