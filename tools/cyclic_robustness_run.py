"""Two-stage provenance and one-shot cost comparison. Native route is locked until release."""
import argparse
import json
from pathlib import Path
import os
import subprocess
import sys
from time import monotonic
from hashlib import sha256

from tools import cyclic_capacity_worker
from tools.cyclic_robustness import produce, raw, save, StageCap
from tools.cyclic_robustness_audit import audit
from tools.cyclic_robustness_compare import tighten
from tools.cyclic_robustness_frame import MODES,build,native
from tools.cyclic_robustness_release import authenticated,require

# Inclusive, cumulative reservations for producer, checker and independent re-extraction/replay.
PANELS = {f"{mode}_{scope}": (mode, scope == "permissive")
          for mode in MODES for scope in ("visible", "permissive")}
STAGES = {"frame": 90}
for action in ("produce", "audit"):
    for panel_name in PANELS:
        STAGES[f"{panel_name}_{action}"] = 95
STAGES["replay"] = 340
MAX_SECONDS=1200
MAX_BYTES=128*1024**2
MAX_RAM=512*1024**2


def toy_visit(emit):
    for span,words,comp in [(("toy/1",0,2),["ckha","ac"],["Ka","ac"]),
                            (("toy/2",2,4),["aat","sh"],["aat","S"])]:
        for witness in ("IT","ZL"):
            for m,items in (("raw",words),("compound",comp)):
                for word in items:
                    emit(("joint",witness,m),span,(1,1),word)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def directory_for(gate):
    return Path("results")/gate["id"].split("-")[0].upper()/"cost_run"


def decode_originals(panel,witness):
    result=[panel["offsets"][i][j] for i,j in witness["deleted"]]
    require(len(set(map(tuple,result)))==witness["cost"],"physical address duplicated or lost")
    return result


def budgets(n,lower,upper,impossible):
    outcomes={}
    for pct in (1,5,10):
        budget=n*pct//100
        label="excluded" if impossible or lower>budget else (
            "compatible" if upper is not None and upper<=budget else "unresolved")
        outcomes[str(pct)]=dict(budget=budget,decision=label)
    return outcomes


def run_stage(stage,root,syn,seconds,pulse_limit=None):
    frame_dir=root/"frame"
    make_frame=lambda: build(toy_visit) if syn else native()
    started=monotonic()
    ticks=0
    def pulse():
        nonlocal ticks
        if monotonic()-started>=seconds or pulse_limit is not None and ticks>=pulse_limit:
            raise StageCap("stage reservation exhausted")
        ticks+=1
    if stage=="frame":
        dataset=make_frame()
        for mode,panel in dataset.items():
            save(frame_dir/(mode+".json"),panel)
        return {m:digest(frame_dir/(m+".json")) for m in MODES}
    # Independently bind every source load to the completed frame's bytes.
    ledger=read(root/"ledger.json")
    pins=ledger["entries"]["frame"]["result"]
    for mode in MODES:
        require(digest(frame_dir/(mode+".json"))==pins[mode],"source bytes changed")
    if stage=="replay":
        rebuilt=make_frame()
        outcome={}
        for name,(m,ghost) in PANELS.items():
            panel=rebuilt[m]
            require(sha256(raw(panel)).hexdigest()==pins[m],"independent re-extraction changed source/offsets")
            d=root/name
            previous=d/"verified.json"
            if not previous.exists():
                outcome[name]=dict(status="unassessed: no original audit checkpoint")
                continue
            # Replay only certs which the original independent auditor actually accepted.
            prior=read(previous)
            recorded=ledger["entries"][name+"_audit"].get("verified_sha256")
            require(recorded is not None and digest(previous)==recorded,"unsealed auditor output")
            replay_dir=root/("replay_"+name)
            for stem,h in prior["verified_sha256"].items():
                require(stem in {"base","upper","lower","impossible"},"unrecognized proof")
                source=d/(stem+".json")
                require(digest(source)==h,"audited certificate changed")
                from shutil import copyfile
                copyfile(source,replay_dir/source.name)
            replay=audit(panel["stretches"],ghost,replay_dir,pulse)
            for key in ("binding","n","target","lower","upper","impossible","verified_sha256"):
                require(replay[key]==prior[key],"independent re-extraction or replay disagrees")
            if "upper" in replay["verified_sha256"]:
                physical=decode_originals(panel,read(replay_dir/"upper.json")["witness"])
                save(replay_dir/"charged_addresses.json",physical)
            outcome[name]=dict(status="reproduced",mode=m,absent_partners=ghost,n=prior["n"],IT=prior["n"],ZL=prior["n"],
                            lower=prior["lower"],upper=prior["upper"],impossible=prior["impossible"],
                            max_retained_upper=prior.get("max_retained_upper"),
                            budgets=budgets(prior["n"],prior["lower"],prior["upper"],prior["impossible"]),
                            offset_sha256=panel["offset_sha256"])
            save(replay_dir/"reproduced.json",outcome[name])
        for mode in MODES:
            names = [mode + suffix for suffix in ("_visible", "_permissive")]
            if all(outcome[name]["status"] == "reproduced" for name in names):
                verified = [read(root / ("replay_" + name) / "verified.json") for name in names]
                combined = tighten(rebuilt[mode]["stretches"], *verified)
                for name, item in zip(names, combined, strict=True):
                    item["budgets"] = budgets(outcome[name]["n"], item["lower"], item["upper"], item["impossible"])
                    outcome[name]["by_inclusion"] = item
                    save(root / ("replay_" + name) / "reproduced.json", outcome[name])
        return outcome
    name,action=stage.rsplit("_",1)
    m,ghost=PANELS[name]
    panel=read(frame_dir/(m+".json"))
    if action=="produce":
        return produce(panel["stretches"],ghost,root/name,pulse)
    if not (root/name/"base.json").exists():
        return dict(status="unassessed: producer left no source-bound checkpoint")
    return audit(panel["stretches"],ghost,root/name,pulse)


def storage(root):
    return sum(p.stat().st_size for p in root.rglob("*") if p.is_file())


def launch(root,stage,syn,seconds,limit):
    args=[sys.executable,"-m","tools.cyclic_robustness_run","--worker",stage,"--seconds",str(seconds)]
    if syn:
        args+=["--fixture",str(root)]
        if limit is not None:
            args+=["--pulses",str(limit)]
    start=monotonic()
    try:
        p=subprocess.run(args,stdout=subprocess.PIPE,timeout=seconds,check=True)
        rec=json.loads(p.stdout)
    except subprocess.TimeoutExpired:
        rec=dict(status="cap",reason="worker wall limit")
    rec["seconds"]=round(monotonic()-start,5)
    return rec


def coordinate(root,gate,syn=False,limits=None):
    """Sequential, one-shot. An interrupted controller does not silently resume a worker."""
    root=Path(root)
    root.mkdir(parents=True,exist_ok=True)
    ledger_file=root/"ledger.json"
    if any(root.iterdir()):
        raise ValueError("prior durable attempt; preserve artifacts, do not rerun or renew its budget")
    # Exclusive acquisition before the first data read. Other controllers cannot win.
    with (root/"claim").open("xb") as f:
        f.write(raw(gate));f.flush();os.fsync(f.fileno())
    ledger=dict(gate=gate,total_wall_cap=MAX_SECONDS,total_bytes_cap=MAX_BYTES,entries={},status="active")
    for name in ("frame",*PANELS,*("replay_"+p for p in PANELS)):
        (root/name).mkdir()
    start=monotonic()
    for stage,reservation in STAGES.items():
        allowed=min(reservation,MAX_SECONDS-(monotonic()-start))
        if allowed<1:
            ledger["status"]="total cap"
            break
        if stage!="frame" and ledger["entries"]["frame"]["status"]!="complete":
            ledger["status"]="unassessed: no verified source frame"
            break
        ledger["entries"][stage]=dict(status="in flight: no rerun",reserved_seconds=allowed)
        save(ledger_file,ledger)
        try:
            rec=launch(root,stage,syn,allowed,(limits or {}).get(stage))
        except Exception as ex:
            ledger["entries"][stage]["status"]="fault"
            ledger["entries"][stage]["error_type"]=type(ex).__name__
            ledger["status"]="fault"
            save(ledger_file,ledger)
            raise
        rec["reserved_seconds"]=allowed
        if stage.endswith("_audit"):
            target=root/stage.rsplit("_",1)[0]/"verified.json"
            rec["verified_sha256"]=digest(target) if target.exists() else None
        if stage=="replay":
            rec["reproduced_sha256"]={name:digest(candidate) for name in PANELS
                if (candidate:=root/("replay_"+name)/"reproduced.json").is_file()}
        ledger["entries"][stage]=rec
        ledger["elapsed_seconds"]=round(monotonic()-start,5)
        require(storage(root)<MAX_BYTES,"combined storage contract violated")
        save(ledger_file,ledger)
    else:
        ledger["status"]="finished"
    save(ledger_file,ledger)
    return ledger


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--worker",choices=STAGES)
    parser.add_argument("--seconds",type=float,default=0)
    parser.add_argument("--fixture",type=Path)
    parser.add_argument("--pulses",type=int)
    args=parser.parse_args()
    syn=args.fixture is not None
    if syn:
        require("cyclic_robustness_fixture" in args.fixture.resolve().parts,"invalid synthetic workspace")
        gate={"id":"synthetic-cyclic-robustness","scope":"invented cases only"}
        root=args.fixture
    else:
        gate=authenticated()
        root=directory_for(gate)
        require(args.pulses is None,"an observation-dependent cap is forbidden")
    if args.worker:
        ledger=read(root/"ledger.json")
        task=ledger["entries"][args.worker]
        require(ledger["gate"]==gate and task["status"]=="in flight: no rerun" and
                task["reserved_seconds"]==args.seconds,"stage not authorized by the active ledger")
        # This also blocks two worker processes consuming the same reservation.
        with (root/(args.worker+".claim")).open("xb") as f:
            f.write(raw(gate));f.flush();os.fsync(f.fileno())
        cyclic_capacity_worker.MEMORY=MAX_RAM
        cyclic_capacity_worker.limit_memory()
        try:
            result=run_stage(args.worker,root,syn,args.seconds,args.pulses)
            out=dict(status="complete",result=result)
        except (StageCap,MemoryError) as exc:
            out=dict(status="cap",reason=type(exc).__name__)
        print(json.dumps(out,separators=(",",":")))
    else:
        from pprint import pprint
        pprint(coordinate(root,gate,syn)["status"])


if __name__=="__main__":
    main()
