"""Prospective engineering fixture: six invented processes, actual books and frozen readers."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import subprocess
import sys

from src.statistics.campaign_books import ordered_pages
from tools.monitored_study_pass import run
from tools.phase1_b3_books import canonical,measures
from tools.phase1_b3_custody import FAMILIES,PANELS,arms,issue,score,selected_bank,store
from tools.phase1_b3_grades import grade,paired
from tools.phase1_b3_offers import train
from tools.phase1_b3_replay import replay

ROOT=Path("tmp/b3_positive_fixture")
OUT=Path("results/preparation/phase1/b3_support_trace")
SETTINGS=(1,1,2,3,1,3)


def allocation():
    rows=[]
    for rank,family in enumerate(FAMILIES):
        n=SETTINGS[rank]
        for stage,slots in (("reference",12),("band",6),("challenge",10 if rank==0 else 0)):
            for i in range(slots):
                chosen=i%n
                for setting in dict.fromkeys([chosen,0] if stage=="reference" else [chosen]):
                    # Five deterministic rivals. The positive family has three
                    # independent random streams for reference, calibration and test.
                    sig=f"g{rank}_s{setting}"+(f"_{stage}_{i}" if rank==0 else "")
                    rows.append(dict(sig=sig,stage=stage,work="invented",index=i,family=family,
                                     fitted=setting==chosen,fixed=setting==0,s=str(setting)))
    return rows


def measure_case(sig):
    parts=sig.split("_");g=int(parts[0][1:]);s=int(parts[1][1:])
    stage=parts[2] if len(parts)>2 else "deterministic"
    i=int(parts[3]) if len(parts)>2 else 0
    rng=Random(int.from_bytes(sha256(("B3-invented-rows-v1/"+sig).encode()).digest()[:8],"big"))
    stock=[a+b+c for a in ("a","ch","qo","sh","k","ot") for b in ("al","or","ed","aii") for c in ("n","dy","l","r")]
    book={}
    # Lengths and a recurring line-start pattern make experimentally distinct
    # families. Calibration deliberately covers stronger mixtures than queries.
    chance=(.02,.55)[i%2] if g==0 and stage=="band" else .22
    for p in ordered_pages():
        for line in range(1,p["maximum"]+1):
            row=rng.choices(stock,k=6)
            row[0]="ol"*(1+g)+("ar"*s)+row[0]
            if rng.random()<chance:row[-1]=row[0]
            if g%2:row[2]=row[1]
            book[p["page"],line]=row
    assert len(book)==3360
    return dict(book=sha256(canonical(list(book.values()))).hexdigest(),
                profiles={w:measures(book,w) for w in ("IT","ZL")})


def read(path):return json.loads(path.read_bytes())


def decisions(rows,profiles):
    folder=ROOT/"offers"
    seal=score(rows,profiles,folder,practice=True)
    store(folder/"commitment.json",seal)
    cells=grade(folder)
    check=replay(folder,cells,expected_slots=list(range(10)),paired=paired(cells))
    summaries={k:{x:r[x] for x in ("counts","false_absent","all_ten_absent_assessed",
               "distinct_book_mark","distinct_books")} for k,r in cells.items()}
    other=profiles["g6_s0"]["profiles"]
    # One independent, genuinely absent pattern, with a nominal location for
    # scheduling only. Test once on each of the three offered memberships.
    absent={}
    for arm,roster in arms(FAMILIES[0],0,"invented").items():
        for w in ("IT","ZL"):
            for p,domains in PANELS.items():
                for m in ("fixed","fitted"):
                    b,c=selected_bank(rows,profiles,m,roster,w,"joint")
                    model=train(b,c,w,domains)
                    call,_=issue(other[w]["joint"],b,model,w,p,b"anonymous-extra",f"{w}/{p}/{m}/{arm}")
                    absent["/".join([arm,w,p,m])]=call["status"]
    return dict(commitment=seal,audit=check,summary=summaries,extra_absent_book=profiles["g6_s0"]["book"],
                extra_absent=absent,settings=SETTINGS,rows=len(rows),unique_books=len(profiles))


def batch():
    ROOT.mkdir(parents=True,exist_ok=True);OUT.mkdir(parents=True,exist_ok=True)
    rows=allocation()
    sigs=list(dict.fromkeys([r["sig"] for r in rows]+["g6_s0"]))
    store(ROOT/"frozen_allocation.json",dict(rows=rows,extra_absent="g6_s0",code=sha256(Path(__file__).read_bytes()).hexdigest()))
    used=0;profiles={}
    for sig in sigs:
        if not (ROOT/(sig+".started")).is_file():
            if used+90+180>1600:raise RuntimeError("fixture resource ceiling")
            subprocess.run([sys.executable,"-B","-m","tools.phase1_b3_positive_fixture",sig],check=True,timeout=150)
        used+=read(ROOT/(sig+".resources.json"))["cpu_seconds"]
        profiles[sig]=read(ROOT/(sig+".json"))
        assert sum(p.stat().st_size for p in ROOT.rglob("*") if p.is_file())<32*1024**2
    assert len({p["book"] for p in profiles.values()})==len(sigs)
    run(ROOT,"evaluated",lambda:decisions(rows,profiles),cpu_cap=180)
    total=used+read(ROOT/"evaluated.resources.json")["cpu_seconds"]
    assert total<1600
    store(OUT/"positive_fixture.json",{**read(ROOT/"evaluated.json"),"cpu":total,
          "allocation":sha256((ROOT/"frozen_allocation.json").read_bytes()).hexdigest()})


if __name__=="__main__":
    if sys.argv[1]=="batch":batch()
    else:
        sig=sys.argv[1]
        assert sig=="g6_s0" or any(r["sig"]==sig for r in allocation())
        run(ROOT,sig,lambda:measure_case(sig),cpu_cap=90)
