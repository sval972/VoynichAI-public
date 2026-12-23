"""Invented SQL boundary defects and independent replay from the released counts."""
import json
import sqlite3
from collections import Counter
from math import factorial,prod
from tools.phase1_herbal_count_only import DEST,PRED,eligible


def tests():
    with sqlite3.connect(":memory:") as c:
        c.execute("create table loci(source_id,page,split,folio_group,locus_id,locus_type,record_json)")
        def example(seg,bounds,flags=()):
            obj=dict(segments=seg,boundaries=bounds,flags=flags,invalid_locus=0,locator="@",
                     locus_number=2,paragraph_start=0,line_analysis_exclusions=[])
            c.execute("delete from loci")
            c.execute("insert into loci values('IT','demo','train','g','loc','P0',?)",(json.dumps(obj),))
            return c.execute(PRED,("demo","train","g","loc","P0")).fetchone()[2:]
        assert example(["ax","bx","cx","dx"],["certain","uncertain","certain"])==(2,1)
        assert example(["ax","","cx"],["certain","certain"])==(0,0)
        assert example(["w","r","?"],["certain","certain"])==(1,0)
        assert example(["a","b"],["certain"],["drawing_interruption"])==(0,0)
        assert example(["a"],[],["truncated"])==(0,0)
        assert example(["a"],[])==(1,0)
    counts=json.loads((DEST/"counts.json").read_bytes())
    for criterion,report in counts["summary"].items():
        sheets={}
        for p in eligible():
            r=counts["by_side"][p["page"]]
            n=r[criterion]
            if n<44:continue
            assert r["both"]==min(r["IT"],r["ZL"]) and r["verified"]<=r["both"]
            key=(p["side"],p["split"],p["records"][0][1],p["records"][0][2],n//44)
            sheets.setdefault(tuple(p["sheet"]),{}).setdefault(p["leaf"],[]).append(key)
        sizes=Counter(tuple(sorted(tuple(sorted(v)) for v in leaves.values())) for leaves in sheets.values())
        assert len(sheets)==report["sheets"]
        assert prod(factorial(n) for n in sizes.values())==report["permutations"]
    print("Six synthetic boundary cases and four grouped-permutation counts verified.")


if __name__=="__main__":tests()
