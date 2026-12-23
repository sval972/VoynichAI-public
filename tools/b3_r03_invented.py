"""Fixed invented input adapter. No command can select historical stocks from this module."""
from hashlib import sha256
import json
from random import Random
import sys

from tools.b3_r03_run import PRACTICE, digest, read
from tools.b3_review_resource_check import inputs
from tools.phase1_b3_custody import FAMILIES, store
from tools.phase1_b3_run import size
from src.statistics.campaign_books import ordered_pages

PACKET = sha256(b"r03 synthetic disk rehearsal, invented stocks").hexdigest()


def plan():
    spec = read(PRACTICE/"schedule.json")
    assert digest(PRACTICE/"geometry.json")==spec["admission_digest"]
    return spec,spec["rows"]


def stock(row):
    assert row["family"]=="delete" and row["stage"]=="band" and row["index"]==0
    rng = Random(367021)
    return {p["page"]:["".join(rng.choices("adeilmnorstuv",k=rng.randint(4,9))) for _ in range(800)]
            for p in ordered_pages()}


def prepare():
    PRACTICE.mkdir(exist_ok=False)
    rows, profiles, geom = inputs()
    pages = [p["page"] for p in ordered_pages()]
    assert len(pages)==152
    windows = [dict(page=p,run=0,start=i*800,stop=(i+1)*800) for i,p in enumerate(pages)]
    store(PRACTICE/"geometry.json",{w:dict(windows=windows) for w in geom})
    store(PRACTICE/"schedule.json",dict(rows=rows,admission_digest=digest(PRACTICE/"geometry.json"),
          cpu_seconds={f:700 for f in (*FAMILIES,"delete")}))
    # Rehearse a resumed generation. All except one book have explicit synthetic
    # fixture seals. The remaining book goes through the actual monitored child.
    for sig,r in {r["sig"]:r for r in rows}.items():
        if r["family"]=="delete" and r["stage"]=="band" and r["index"]==0:
            continue
        folder = PRACTICE/r["family"]
        folder.mkdir(exist_ok=True)
        p = profiles.pop(sig)
        used = p["details"]["consumed"]
        p["details"]["consumed"] = {page:used[f"page{i}"] for i,page in enumerate(pages)}
        store(folder/(sig+".grant.json"),dict(sig=sig,packet=PACKET,python_cpu=120,total_cpu=125))
        store(folder/(sig+".started"),dict(invented_import=True))
        store(folder/(sig+".resources.json"),dict(invented_import=True))
        data = store(folder/(sig+".json"),p)
        store(folder/(sig+".seal.json"),dict(sig=sig,data=data,monitor=digest(folder/(sig+".resources.json"))))
        store(folder/(sig+".process.json"),dict(whole_python_cpu=0,invented_import=True))
        assert size(folder)<124*1024**2
    assert len(profiles)==1
    store(PRACTICE/"import.json",dict(imports=173,computed_child=next(iter(profiles)),source="invented"))


if __name__=="__main__" and sys.argv[1:]==["prepare"]:
    from tools.monitored_study_pass import run
    # preparation creates its own new scratch root, and has no historical mode.
    run(PRACTICE.parent,"b3_r03_prepare_01",prepare,cpu_cap=120)
