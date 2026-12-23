"""Checkpointed known-mechanism challenge. The scorer receives only anonymous measurements."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter

from src.statistics.campaign_books import ROOT, seed_for
from src.statistics.campaign_calibration import PANELS, ROSTER, assign, calibrate, distances
from src.statistics.campaign_scoring import calibration_counts
from tools.campaign_known_book import save

OUT=ROOT/"results/E2359/calibration_v1"
STAGES={"reference":4,"band":6,"challenge":10}
READINGS=("ZL","IT")


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def roster_sets():
    yield "all",ROSTER
    for family in ROSTER:
        yield "without_"+family,tuple(f for f in ROSTER if f!=family)


def initialize():
    OUT.mkdir(parents=True,exist_ok=True)
    files=[ROOT/"experiments/E2359_KNOWN_CHALLENGE.md",Path(__file__).resolve(),
           ROOT/"tools/campaign_known_book.py",ROOT/"tools/campaign_development_layout.py",
           *(ROOT/f"src/statistics/campaign_{name}.py" for name in
             ("books","calibration","generators","order","panel","prediction","rivals","scoring")),
           ROOT/"src/corpus/campaign_slots.py",
           *sorted((ROOT/"results/E2359/calibration_design").glob("*.jsonl")),
           *sorted((ROOT/"results/E2359/admission").glob("*.json"))]
    hashes={f.relative_to(ROOT).as_posix():digest(f) for f in files}
    freeze=OUT/"freeze.json"
    if freeze.exists():
        if read(freeze)["files"]!=hashes:
            raise ValueError("Frozen implementation or source changed")
        return
    numbers=list(range(60))
    random.SystemRandom().shuffle(numbers)
    key=[]
    for family in ROSTER:
        for i in range(STAGES["challenge"]):
            key.append(dict(family=family,replicate=i,id=f"book_{numbers.pop():03}"))
    save(OUT/"truth.json",key)
    commits=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    save(freeze,dict(files=hashes,base_commit=commits,truth_sha256=digest(OUT/"truth.json"),
                     python=sys.version,stages=STAGES,roster=ROSTER))


def work(job):
    stage,family,i,ident=job
    seed=seed_for("E2359-2026-11-23",stage,i)
    folder=OUT/stage/ident
    folder.mkdir(parents=True,exist_ok=True)
    base=[sys.executable,"-B","-m","tools.campaign_known_book",str(folder.relative_to(ROOT))]
    options=[("--generate",family,"--partition",stage,"--seed",str(seed))] if not (folder/"known_book.json.gz").exists() else []
    options.extend(("--witness",w) for w in READINGS if not (folder/(w+".json")).exists())
    for args in options:
        if args[0]=="--witness":
            if digest(folder/"known_book.json.gz")!=read(folder/"generation.json")["sha256"]:
                raise ValueError("Book checksum mismatch")
        tick=perf_counter()
        log=folder/(args[1]+".log")
        with log.open("ab") as out:
            subprocess.run(base+list(args),cwd=ROOT,stdout=out,stderr=subprocess.STDOUT,timeout=900,
                           env={**os.environ,"PYTHONHASHSEED":"0"},check=True)
        print(stage,ident,args[0],round(perf_counter()-tick,2),flush=True)
    save(folder/"complete.json",{w:digest(folder/(w+".json")) for w in READINGS})


def produce(stage):
    if stage=="challenge":
        if not (OUT/"thresholds.json").exists():
            raise ValueError("Freeze known-control thresholds before challenge generation")
        key=read(OUT/"truth.json")
        jobs=[(stage,r["family"],r["replicate"],r["id"]) for r in sorted(key,key=lambda x:x["id"])]
    else:
        jobs=[(stage,f,i,f+"_"+str(i)) for i in range(STAGES[stage]) for f in ROSTER]
    with ThreadPoolExecutor(max_workers=2) as pool:
        for _ in pool.map(work,jobs):
            pass


def labeled(stage,w):
    return {f:[read(OUT/stage/(f+"_"+str(i))/(w+".json")) for i in range(STAGES[stage])] for f in ROSTER}


def thresholds():
    settings={}
    for w in READINGS:
        reference,band=labeled("reference",w),labeled("band",w)
        settings[w]={}
        for name,roster in roster_sets():
            scale,panels=calibrate({f:reference[f] for f in roster},{f:band[f] for f in roster},w)
            settings[w][name]=dict(scale=scale,panels=panels)
    target=OUT/"thresholds.json"
    if target.exists() and read(target)!=json.loads(json.dumps(settings)):
        raise ValueError("Frozen thresholds changed")
    save(target,settings)


def score():
    thresholds=read(OUT/"thresholds.json")
    for w in READINGS:
        refs=labeled("reference",w)
        results={}
        for folder in sorted((OUT/"challenge").glob("book_*")):
            target=read(folder/(w+".json"))
            tables={}
            for name,roster in roster_sets():
                config=thresholds[w][name]
                scale={int(k):v for k,v in config["scale"].items()}
                tables[name]={}
                for panel,domains in PANELS.items():
                    values={f:distances(target,refs[f],scale,domains,w) for f in roster}
                    tables[name][panel]=dict(**assign(values,config["panels"][panel]),values=values)
            results[folder.name]=tables
        if len(results)!=60:
            raise ValueError("Incomplete anonymous challenge")
        save(OUT/("assignments_"+w+".json.gz"),results,True)


def reveal():
    import gzip
    if not all((OUT/("assignments_"+w+".json.gz")).exists() for w in READINGS):
        raise ValueError("Complete both anonymous prediction releases first")
    if digest(OUT/"truth.json")!=read(OUT/"freeze.json")["truth_sha256"]:
        raise ValueError("Truth key changed")
    key=read(OUT/"truth.json")
    report={}
    for w in READINGS:
        predictions=json.loads(gzip.decompress((OUT/("assignments_"+w+".json.gz")).read_bytes()))
        report[w]={}
        for panel in PANELS:
            trials=[]
            details=[]
            for row in key:
                ident,f=row["id"],row["family"]
                pred=predictions[ident]
                a,b=pred["all"][panel],pred["without_"+f][panel]
                trials.append((ident,f,a["accepted"],b["accepted"]))
                details.append(dict(id=ident,truth=f,present=a["status"],assigned=a["accepted"],
                                    omitted=b["status"],false_accepted=b["accepted"]))
            counts=calibration_counts(trials,ROSTER)
            for c in counts.values():
                c["confusion"]={" + ".join(k) or "no assignment":v for k,v in c["confusion"].items()}
            report[w][panel]=dict(counts=counts,cases=details,passed=all(c["pass"] for c in counts.values()))
    save(OUT/"recovery.json",report)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("action",choices=("initialize","known","challenge","score","reveal"))
    action=p.parse_args().action
    if action in ("initialize","known","challenge"):
        initialize()
    if action=="known":
        produce("reference")
        produce("band")
        thresholds()
    elif action=="challenge":
        produce("challenge")
    elif action=="score":
        score()
    elif action=="reveal":
        reveal()
