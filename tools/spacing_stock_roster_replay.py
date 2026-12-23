"""Read-only second roster recovery. Reads no prices and constructs no dictionary."""
from collections import Counter
from hashlib import sha256
from itertools import accumulate
import json
from pathlib import Path
import re

from tools.audit_three_stock_study import JOIN
from tools.sheet_coverage_frame import connection


def replay():
    record=json.loads(Path("results/E2392/frame.json").read_bytes())
    pages=json.loads(Path("results/E2389/frame.json").read_bytes())["pages"]
    sql=JOIN[:JOIN.index("SELECT x.value")]+"""
        SELECT m.locus_id,a.ts,b.ts FROM matched m
        JOIN local a ON a.locus_id=m.locus_id AND a.source_id='IT'
        JOIN local b ON b.locus_id=m.locus_id AND b.source_id='ZL'
    """
    trans=dict(zip(("ckh","cth","cph","cfh","ch","sh"),"KTPFCS",strict=True))
    counts={mode:Counter() for mode in ("raw","compound")}
    slots=Counter()
    seen=set()
    with connection() as db:
        for _,_,group,page,split in pages:
            for loc,src1,src2 in db.execute(sql,(group,page,split)):
                key=f"{page}/{loc}"
                assert key not in seen
                seen.add(key)
                row=record["lines"][key]
                arms=[json.loads(x) for x in (src1,src2)]
                assert row["agreed_ranks_one_based"]==[i for i,(a,b) in enumerate(zip(*arms,strict=True),1) if a==b]
                for mode in counts:
                    a,b=arms if mode=="raw" else [[re.sub("ckh|cth|cph|cfh|ch|sh",lambda m:trans[m[0]],w) for w in words] for words in arms]
                    stream="".join(a)
                    if stream!="".join(b):
                        assert row[mode]=="unequal unspaced streams"
                        continue
                    entry=row[mode]
                    assert entry["IT"]==list(accumulate(map(len,a)))[:-1]
                    assert entry["ZL"]==list(accumulate(map(len,b)))[:-1]
                    assert entry["stream_sha256"]==sha256(stream.encode()).hexdigest()
                    assert a==b  # reported admission observation for this particular frame
                    counts[mode].update(a)
                    slots[mode]+=len(stream)-1
    assert seen=={k for k,r in record["lines"].items() if r["reason"]=="original enrollment"}
    for m,values in counts.items(): assert values==record["views"][m]["invariant_counts"]
    return dict(checked_original_lines=len(seen),internal_offsets=dict(slots),
                types={m:len(c) for m,c in counts.items()})


if __name__=="__main__": print(replay())
