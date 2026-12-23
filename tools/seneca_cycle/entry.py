"""Future registered execution only. Invoke each stage in a separate isolated process."""
import sys
if not sys.flags.isolated or not sys.flags.dont_write_bytecode or sys.flags.optimize:
    raise SystemExit("require -I -B and assertions")
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import threading
import time
from zipfile import ZipFile

RID="phase1-seneca-cycle-methods-r01"
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ARCHIVE=ROOT/"review_archive"/RID
STAGES=("custody","fit","admit","forecast","audit")
LEDGER=ROOT/"results"/"request_ledgers"/RID
CAPS=(60,450,180,3150,3360)
EXPECTED={"seneca":"079db8ee6c09bd08233441a06d7fc5a1c15331f28d868257dcc97910dd7fb74d",
          "compagni":"fa1ec646b9c41e757a5a4174a2a6c0817cbffb7aafd57140860b5b6ed9fcabf0",
          "ledger":"5ea98a1970b1e7ea9d2532780cca24503e9171396717ff37bd07672e6c802bfb",
          "reference":"cff27136a2b71f06218851dbdfa5dc8a7c75c2018f7dd7f99a683eebc128999c",
          "layout":"12b025f87e5e83928b8c98faa5d511ebd8d45a02b088dccfa8ea523d49c5c7a9"}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def gate():
    assert Path.cwd().resolve()==ROOT
    assert sys.version_info[:3]==(3,12,16)
    assert digest(Path(sys.executable))=="574028dd6fda41d2dc10829d7a3e1a23e92a06de4f120f0655a32439a7f0869a"
    binding=load(ARCHIVE/"supervisory_binding.json")
    eid=binding["registered_id"]
    assert re.fullmatch("E[0-9]+",eid) and int(eid[1:])>2410
    reg=(ROOT/binding["registration"]["path"]).resolve()
    assert reg.parent==ROOT/"experiments" and reg.name.startswith(eid+"_")
    assert digest(reg)==binding["registration"]["sha256"]
    assert not any(p!=reg and RID.encode() in p.read_bytes() for p in reg.parent.glob("E[0-9]*.md"))
    pins={}
    for line in reg.read_text(encoding="utf8").splitlines():
        if line.startswith("archive-sha256 "):
            _,name,value=line.split()
            assert name not in pins
            pins[name]=value
    assert set(pins)=={"request.json","confirmed.json","prompt.md","packet.zip","return.json","claim.json",
                       "receipt.json","CYCLE_REVIEW.md","supervisory_release.json"}
    assert all(digest(ARCHIVE/name)==pin for name,pin in pins.items())
    assert pins["supervisory_release.json"]==binding["grant_sha256"]
    grant,q,r,c,ack,conf=[load(ARCHIVE/(name+".json")) for name in
                          ("supervisory_release","request","return","claim","receipt","confirmed")]
    assert all(v["id"]==RID for v in [binding,grant,q,r,c,ack,conf])
    assert grant["registered_id"]==eid and grant["one_shot_authorized"] is True and grant["sole_registration"] is True
    assert q["parent_id"] is ack["parent_id"] is None and ack["disposition"]=="PROCEED AS FROZEN"
    assert q["expected_filename"]==r["filename"]=="CYCLE_REVIEW.md" and c["claim_token"]==r["claim_token"]
    assert re.fullmatch("[a-f0-9]{40}",ack["return_commit"])
    for name,k in (("packet.zip","packet_sha256"),("prompt.md","prompt_sha256")):
        assert q[k]==r[k]==ack[k]==pins[name]
    assert q["packet_sha256"]==conf["packet_sha256"]
    assert ack["result_sha256"]==r["result_sha256"]==pins["CYCLE_REVIEW.md"]==grant["original_sha256"]
    with ZipFile(ARCHIVE/"packet.zip") as z:
        frozen=json.loads(z.read("PINS.json"))
        assert sorted(z.namelist())==sorted([*frozen,"PINS.json"])
        scripts={p.name for p in HERE.glob("*.py")}
        assert scripts=={n for n in frozen if n.endswith(".py")} and "entry.py" in scripts
        assert all(sha256(z.read(n)).hexdigest()==v for n,v in frozen.items())
        assert all(digest(HERE/n)==frozen[n] for n in scripts)
    if not sys.path[0]==str(HERE):
        sys.path.insert(0,str(HERE))
    from review_check import parse_methods_review
    review=parse_methods_review(RID,(ARCHIVE/"CYCLE_REVIEW.md").read_bytes())
    assert review.verdict=="PROCEED AS FROZEN" and list(review.mandatory_conditions)==grant["conditions"]
    assert len(grant["evidence"])==len(grant["conditions"])
    for evidence in grant["evidence"]:
        path=(ROOT/evidence["path"]).resolve()
        assert path.is_relative_to(ROOT) and digest(path)==evidence["sha256"]
    assert set(grant["inputs"])==set(EXPECTED)
    import numpy,lxml
    assert (numpy.__version__,lxml.__version__)==("2.3.5","6.1.1")
    return grant,digest(reg)


class Budget:
    def __init__(self,stage,start,prior):
        from monitor import memory
        self.measure=memory
        self.start=start
        self.cap=min(CAPS[STAGES.index(stage)],7200-prior)
        self.case=None
        self.stop=threading.Event()
        self.check()

    def check(self):
        counters=self.measure()
        cpu=time.process_time()
        if (counters["peak_working_set_bytes"]>512*1024**2 or cpu-self.start>self.cap or
            (self.case is not None and cpu-self.case>90)):
            raise RuntimeError("resource cap")
        return counters

    def begin_case(self):
        self.case=time.process_time()

    def end_case(self):
        self.check()
        self.case=None

    def watch(self):
        try:
            while not self.stop.wait(.1):
                self.check()
        except BaseException:
            os._exit(4)


def prior_stages(stage,registration,pipeline):
    i=STAGES.index(stage)
    previous={}
    prior=0
    chain=registration
    for prev in STAGES[:i]:
        record=pipeline.read(LEDGER/(prev+".json"),(LEDGER/(prev+".seal")).read_text())
        assert record["parent"]==chain and record["stage"]==prev
        assert load(LEDGER/(prev+".start"))==dict(parent=chain,stage=prev)
        chain=digest(LEDGER/(prev+".json"))
        prior+=record["cpu"]
        previous=record
    assert not any((LEDGER/(later+suffix)).exists() for later in STAGES[i:] for suffix in (".start",".json",".seal"))
    return prior,chain,previous


def execute(stage):
    start=time.process_time()
    grant,registration=gate()
    import pipeline
    prior,chain,previous=prior_stages(stage,registration,pipeline)
    budget=Budget(stage,start,prior)
    folder=LEDGER/"private"
    if stage=="custody":
        LEDGER.mkdir(parents=True,exist_ok=False)
    pipeline.save(LEDGER/(stage+".start"),dict(stage=stage,parent=chain))
    watch=threading.Thread(target=budget.watch,daemon=True)
    watch.start()
    names=("seneca","compagni","ledger") if stage=="custody" else ("layout","reference")
    files={}
    for name in names:
        path=(ROOT/grant["inputs"][name]).resolve()
        assert path.is_relative_to(ROOT)
        files[name]=path.read_bytes()
        assert sha256(files[name]).hexdigest()==EXPECTED[name]
    if stage=="custody":
        import custodian
        folder.mkdir()
        value=pipeline.isolate(folder,*custodian.produce(files))
    else:
        value=pipeline.execute(stage,folder,previous,json.loads(files["layout"])["plan"],
                               json.loads(files["reference"]),budget)
    assert gate()==(grant,registration)
    assert all(digest(ROOT/grant["inputs"][n])==EXPECTED[n] for n in names)
    record=dict(stage=stage,parent=chain,artifacts=value,resources=budget.check(),cpu=time.process_time()-start)
    seal=pipeline.save(LEDGER/(stage+".json"),record)
    budget.check()
    budget.stop.set()
    watch.join()
    with (LEDGER/(stage+".seal")).open("x") as f:
        f.write(seal)
        f.flush()
        os.fsync(f.fileno())
    print(stage,seal,record["cpu"],record["resources"]["peak_working_set_bytes"])


if __name__=="__main__":
    try:
        assert len(sys.argv)==2 and sys.argv[1] in STAGES
        execute(sys.argv[1])
    except BaseException:
        raise SystemExit("Gate or execution failure. Preserve markers; refer without retry.")

