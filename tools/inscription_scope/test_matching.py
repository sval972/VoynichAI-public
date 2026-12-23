"""In-memory pairing oracle and denied SQL tests. No live entry."""
from itertools import combinations_with_replacement
from pathlib import Path
import sqlite3
import sys

sys.path.insert(0,str(Path(__file__).absolute().parent))
from projection import maximum, permit, compute
from launch import SCHEMA


def pair(cells):
    if len(cells)<2:
        return 0
    best = pair(cells[1:])
    for j in range(1,len(cells)):
        if cells[0] & cells[j]:
            best = max(best,1+pair(cells[1:j]+cells[j+1:]))
    return best


def test():
    n = 0
    for k in range(7):
        for masks in combinations_with_replacement(range(1,8),k):
            options = {j:{i for i in range(3) if 1<<i & v} for j,v in enumerate(masks)}
            assert maximum(options)==pair(masks)
            n += 1
    db = sqlite3.connect(":memory:",cached_statements=0)
    db.execute(SCHEMA)
    pages, meta = {}, []
    for i in range(1,5):
        g = f"f{i}"
        for side,t in (("r1","L0"),("r2" if i!=3 else "v","P0")):
            p = g+side
            pages[p] = g,"train",i
            meta.append(dict(page=p,davis="1",labels=[["A","1","P" if i==4 and t=="L0" else "H"]]))
            for w in ("IT","ZL"):
                db.execute("INSERT INTO loci VALUES (?,?,?,?,?,?,?,?,?,?)",
                           (w,p+(".1" if w=="IT" else ".2"),"x",p,g,"train","",t,int(t=="P0"),"!"))
    assert compute(db,pages,meta)==dict(broad=1,strict=1)
    for statement in ("SELECT record_json FROM loci","SELECT transcriber FROM loci",
                      "SELECT length(locus_type) FROM loci","DELETE FROM loci"):
        try:
            db.execute(statement)
        except sqlite3.DatabaseError:
            continue
        raise AssertionError
    db.close()
    print(n,"graphs and mixed-panel controls passed")


if __name__=="__main__" and __debug__:
    test()
