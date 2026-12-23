"""Invented SQL custody, chart and certificate checks for a future historical-unit comparison."""
from copy import deepcopy
from itertools import combinations_with_replacement
from pathlib import Path
import json
import sqlite3
import subprocess
import sys
import tempfile
from tools import length_slots_release as r
from tools import zodiac_length_hall_practice as old


def fixture_projection(defect=False):
    db=sqlite3.connect(":memory:")
    db.execute("CREATE TABLE loci(page,folio_group,split,locus_type,source_id,locus_id,record_json,alphabet)")
    rows=[];members=[];pages={}
    sizes=r.SIZES
    for i,n in enumerate(sizes):
        page=f"z{i:02d}a";pages[page]=n+3
        for j in range(n+3):
            loc=f"{page}.{j:02d}"
            if j<n:members.append([page,loc])
            for w in ("IT","ZL"):
                word="iin" if n==22 else "a"
                tokens=[word,"a"] if j==n else [word]
                clean="different" if j==n+1 and w=="ZL" else word
                obj=dict(source_sha256=w,source_line_start=j,source_line_end=j,invalid_locus=0,locator="@",
                         flags=[],boundaries=["possible"] if j==n+2 else [],strict_tokens=tokens,
                         text_without_comments=clean,inline_annotations=["!1:00"])
                db.execute("INSERT INTO loci VALUES(?,?,?,?,?,?,?,?)",(page,page[:3],"train","Lz",w,loc,json.dumps(obj),"EvaT" if w=="IT" else "Eva-"))
                rows.append([w,page,loc,j,j])
    p=r.projection.original
    expected=dict(sources={"IT":"IT","ZL":"ZL"},source_rows=p.digest(p.enc(sorted(rows))),
                  membership=p.digest(p.enc(members)),eligible=sum(sizes),sizes=sizes)
    if defect:expected["membership"]="0"*64
    try:return r.projection.project(db,pages,expected)
    finally:db.close()


def reject(f):
    try:f()
    except (AssertionError,ValueError):return
    raise AssertionError("corruption accepted")


def main():
    p=r.projection.possibilities("iin")
    assert p["literal"]==[3] and 1 in p["FSG"] and 3 in p["FSG"]
    assert r.projection.possibilities("cth")["FSG"]==[2]
    assert r.projection.possibilities("z",False)["mixed"]==[]
    reject(lambda:fixture_projection(True))
    a=[[],[1],[2],[3],[1,2],[1,3],[2,3],[1,2,3]]
    tiny=0
    for pp in combinations_with_replacement(list(combinations_with_replacement(a,2)),2):
        raw=[list(p) for p in pp];truth=old.brute(raw)
        for cap in (2,3):
            rec=r.cert.solve(raw,cap=cap)
            q=r.audit.verify(raw,rec,cap)
            assert q["interval"][0]<=truth<=q["interval"][1]
            assert q["decision"]==("feasible" if truth<=cap else "excluded")
            tiny+=1
    raw=[[[1,2]]*22,[[2,3]]*18]
    lim=r.cert.solve(raw,budget=0)
    assert r.audit.verify(raw,lim)["decision"]=="unresolved"
    wild=[[[]]*22,[[]]*18]
    assert r.audit.verify(wild,r.cert.solve(wild))["interval"]==[22,22]
    bad=deepcopy(lim);bad["witness"]["assignments"][0]=[0]*22
    reject(lambda:r.audit.verify(raw,bad))
    bad=deepcopy(lim);bad["proof"]=[0,[1,2],[]]
    reject(lambda:r.audit.verify(raw,bad))
    bad=deepcopy(lim);bad["disjoint_pack"]=[[1,2],[2,3]]
    reject(lambda:r.audit.verify(raw,bad))
    screened=r.cert.solve([[[1,2]]*22,[[3,4]]*18])
    assert r.audit.verify([[[1,2]]*22,[[3,4]]*18],screened)["interval"]==[40,40]
    with tempfile.TemporaryDirectory(dir="tmp") as td:
        folder=Path(td)/"invented_length_slots"
        for mode in ("custody","producer","audit"):
            subprocess.run([sys.executable,"-B","-m","tools.length_slots_practice",str(folder),mode],check=True)
        results=r.read(folder/"audit.json")
        assert results==r.read(folder/"producer.json")
        stats={m:r.read(folder/(m+".resources.json")) for m in ("custody","producer","audit")}
        data=r.read(folder/"length_sets.json");data["literal"][0].append([1])
        reject(lambda:r.validate(data,r.SIZES))
    dest=Path("results/preparation/zodiac_length_sets_practice.json")
    with dest.open("x") as out:json.dump(dict(tiny_decisions=tiny,simulated=results,resources=stats,
          interrupted=lim["stop"],wildcard_optimum=22,corruptions_rejected=5),out,sort_keys=True)


if __name__=="__main__":
    if len(sys.argv)==1:main()
    else:
        folder=Path(sys.argv[1])
        assert folder.parent.resolve().is_relative_to(Path("tmp").resolve()) and folder.name=="invented_length_slots"
        r.stage(folder,sys.argv[2],fixture_projection,sta_floor=22)
