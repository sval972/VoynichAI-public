"""Freeze physical-sheet split and witness-specific opportunities without fetching spellings."""
import json
from collections import defaultdict
from pathlib import Path

OUT = Path("results/feasibility/stock_pairing")


def frame():
    from tools.three_stock_frame import pages, connection, WHERE
    sheets = defaultdict(list)
    for q, mate, group, side, split in pages():
        sheets[f"{q}:{mate}"].append((group, side, split))
    result = {}
    with connection() as db:
        for sheet, rows in sheets.items():
            fit = all(split == "train" for _, _, split in rows)
            lines = []
            for group, side, split in rows:
                if not fit and split != "validation":
                    continue
                slots = defaultdict(lambda: defaultdict(list))
                for loc, wit, size, usable in db.execute(
                    "SELECT locus_id,source_id,json_array_length(record_json,'$.segments'),"
                    "eligible AND json_extract(record_json,'$.line_analysis_eligible') AND "
                    "json_array_length(record_json,'$.strict_tokens')=json_array_length(record_json,'$.segments') "
                    "FROM loci WHERE "+WHERE+" ORDER BY locus_id,source_id", (side, group, split)):
                    slots[loc][wit].append((size, usable))
                for loc, arms in sorted(slots.items()):
                    counts = {w: int(a[0][0]) if len(a)==1 and a[0][1] else 0
                              for w, a in arms.items()}
                    lines.append([side, loc, counts.get("IT",0), counts.get("ZL",0)])
            result[sheet] = dict(fit=fit, pages=rows, lines=lines)
    return result


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    data=frame()
    raw=(json.dumps(data,separators=(",",":"))+"\n").encode()
    p=OUT/"mask.json"
    if p.exists(): assert p.read_bytes()==raw
    else: p.write_bytes(raw)
    for fit in [True,False]:
        s=[v for v in data.values() if v["fit"]==fit]
        print(fit,len(s),[sum(row[i] for k in s for row in k["lines"]) for i in [2,3]])
