"""Timed standalone synthetic benchmark and reusable stdin-only source-agnostic workers."""
import argparse
import json
from pathlib import Path
import random
import subprocess
import sys
from time import monotonic

from tools import cyclic_capacity_worker
from tools.cyclic_robustness import StageCap, produce, raw, save
from tools.cyclic_robustness_audit import audit


OUT=Path("results/preparation/20261203_cyclic_benchmark")
PROFILES={"noise":(25095,25,737,311207), "ties":(22438,20,737,500237),
          "impossible":(23000,23,737,902307)}
WORKER_SECONDS=360
TOTAL_SECONDS=1200
MEMORY=512*1024**2


def synthetic(profile):
    n,k,spans,seed=PROFILES[profile]
    rng=random.Random(seed)
    letters=[chr(65+i) for i in range(k)]
    rows=[]
    pointer=0
    for i in range(spans):
        length=n//spans+int(i<n%spans)
        if profile=="noise":
            row="".join(rng.choices(letters,k=length))
        elif profile=="ties":
            row="".join(letters[((pointer+j)//2)%k] for j in range(length))
        else:
            row=letters[i%k]*length
        rows.append(row)
        pointer+=length
    assert len(set("".join(rows)))==k
    return rows


def worker(role, directory, cap, pulse_limit):
    cyclic_capacity_worker.MEMORY=MEMORY
    cyclic_capacity_worker.limit_memory()
    payload=json.load(sys.stdin)
    if set(payload)!={"stretches","invisible"} or type(payload["invisible"])is not bool or (
            type(payload["stretches"]) is not list or not all(type(s) is str for s in payload["stretches"])):
        raise ValueError("expected only a list of original stretches and the ghost flag")
    started=monotonic()
    ticks=0
    def pulse():
        nonlocal ticks
        if monotonic()-started>=cap or pulse_limit is not None and ticks>=pulse_limit:
            raise StageCap("registered time/operation ceiling")
        ticks+=1
    fn=produce if role=="producer" else audit
    try:
        result=fn(payload["stretches"],payload["invisible"],directory,pulse)
        status="complete"
    except (StageCap,MemoryError) as exc:
        status="cap"
        result={"reason":type(exc).__name__}
    print(json.dumps(dict(status=status,pulses=ticks,seconds=round(monotonic()-started,3),result=result)))


def invoke(rows, ghost, directory, role, cutoff, pulse_limit=None):
    remaining=cutoff-monotonic()
    if remaining<1:
        return dict(status="cap",reason="total elapsed ceiling")
    seconds=min(WORKER_SECONDS,remaining)
    cmd=[sys.executable,"-m","tools.cyclic_robustness_benchmark",role,str(directory),"--seconds",str(seconds)]
    if pulse_limit is not None:
        cmd+=["--pulses",str(pulse_limit)]
    started=monotonic()
    try:
        proc=subprocess.run(cmd,input=raw(dict(stretches=rows,invisible=ghost)),capture_output=True,
                            timeout=seconds,check=True)
    except subprocess.TimeoutExpired:
        return dict(status="cap",reason="subprocess wall ceiling",wall_seconds=round(monotonic()-started,3))
    rec=json.loads(proc.stdout)
    rec["wall_seconds"]=round(monotonic()-started,3)
    return rec


def benchmark():
    OUT.mkdir(parents=True,exist_ok=True)
    guard=OUT/"started.json"
    if guard.exists():
        raise ValueError("prior run preserved; do not restart or reset budget")
    start=monotonic()
    save(guard,dict(profiles=PROFILES,worker_seconds=WORKER_SECONDS,total_seconds=TOTAL_SECONDS,
                    worker_bytes=MEMORY,panel_bytes=12*1024**2,total_bytes=128*1024**2))
    summaries=[]
    for profile in PROFILES:
        rows=synthetic(profile)
        for ghost in (False,True):
            directory=OUT/(profile+("_ghost" if ghost else "_observable"))
            directory.mkdir()
            rec=dict(profile=profile,ghost=ghost)
            for role in ("producer","auditor"):
                if role=="auditor" and not (directory/"base.json").exists():
                    rec[role]=dict(status="unavailable",reason="producer left no bound checkpoint")
                    continue
                rec[role]=invoke(rows,ghost,directory,role,start+TOTAL_SECONDS)
            if (directory/"verified.json").exists():
                rec["published"]=json.loads((directory/"verified.json").read_bytes())
            else:
                rec["published"]=None
            summaries.append(rec)
            total_bytes=sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
            if total_bytes>128*1024**2:
                raise ValueError("aggregate storage cap violation")
            save(OUT/"summary.json",dict(panels=summaries,seconds=round(monotonic()-start,3),bytes=total_bytes))
            print(profile,ghost,rec["producer"]["status"],rec["auditor"]["status"],
                  "seconds",round(monotonic()-start,2),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=("producer","auditor","benchmark"))
    p.add_argument("directory",nargs="?",type=Path)
    p.add_argument("--seconds",type=float,default=WORKER_SECONDS)
    p.add_argument("--pulses",type=int)
    args=p.parse_args()
    if args.mode=="benchmark":
        benchmark()
    else:
        worker(args.mode,args.directory,args.seconds,args.pulses)
