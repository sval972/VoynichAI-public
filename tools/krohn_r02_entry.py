"""Single-request local entry. Execute as an isolated script under the registered runtime."""
import sys
if not sys.flags.isolated or not sys.dont_write_bytecode or sys.flags.optimize:
    raise SystemExit("require -I -B without optimization")

from hashlib import file_digest, sha256
import json
import os
from pathlib import Path
import re
import sqlite3
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
RID="phase1-vitruvius-technical-prose-methods-r02"
PARENT=RID[:-1]+"1"
MODES=("custody","fit","admit","forecast","audit")
ARCHIVE=ROOT/"review_archive"/RID
LEDGER=ROOT/"results"/"request_ledgers"/RID
FILES=("request.json","packet.zip","prompt.md","confirmed.json","return.json","receipt.json","claim.json",
       "TECHNICAL_REVIEW.md","parent_review.md")
CONFIG="experiments/krohn_r02_config.json"


def need(ok):
    if not ok:raise ValueError("integrity")


def read(p):
    return json.loads(p.read_bytes())


def digest(p):
    with p.open("rb") as f:return file_digest(f,"sha256").hexdigest()


def seal(path,value):
    raw=json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    with path.open("xb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())


def checked_path(s):
    p=(ROOT/s).resolve()
    need(p.is_relative_to(ROOT))
    return p


def gate():
    need(Path.cwd().resolve()==ROOT)
    bind=read(ARCHIVE/"supervisory_binding.json")
    eid=bind["registered_id"]
    need(re.fullmatch(r"E[0-9]+",eid) and int(eid[1:])>2408 and bind["id"]==RID)
    reg=checked_path(bind["registration"]["path"])
    need(reg.parent==ROOT/"experiments" and reg.name.startswith(eid+"_") and digest(reg)==bind["registration"]["sha256"])
    need(not any(p!=reg and RID.encode() in p.read_bytes() for p in reg.parent.glob("E[0-9]*.md")))
    records={}
    for line in reg.read_text(encoding="utf8").splitlines():
        if line.startswith("archive-sha256 "):
            _,name,expected=line.split()
            need(name not in records)
            records[name]=expected
    need(set(records)==set(FILES)|{"supervisory_release.json"})
    for name,pin in records.items():
        need(digest(ARCHIVE/name)==pin)
    grant=read(ARCHIVE/"supervisory_release.json")
    need(bind["grant_sha256"]==records["supervisory_release.json"] and grant["id"]==RID and grant["registered_id"]==eid
         and grant["sole_registration"] is True and grant["one_shot_authorized"] is True)
    q,ret,ack,claim,conf=(read(ARCHIVE/n) for n in ("request.json","return.json","receipt.json","claim.json","confirmed.json"))
    need(q["id"]==claim["id"]==ret["id"]==ack["id"]==conf["id"]==RID)
    need(q["parent_id"]==ack["parent_id"]==PARENT and q["parent_result_sha256"]==records["parent_review.md"])
    need(q["expected_filename"]==ret["filename"]=="TECHNICAL_REVIEW.md" and ret["claim_token"]==claim["claim_token"])
    need(ret["result_sha256"]==ack["result_sha256"]==records["TECHNICAL_REVIEW.md"]==grant["original_sha256"])
    for k,name in (("packet_sha256","packet.zip"),("prompt_sha256","prompt.md")):
        need(q[k]==ret[k]==ack[k]==records[name])
    need(conf["packet_sha256"]==q["packet_sha256"] and re.fullmatch("[0-9a-f]{40}",ack["return_commit"]))
    with ZipFile(ARCHIVE/"packet.zip") as z:
        pins=json.loads(z.read("PINS.json"))
        need(("tools/krohn_r02_entry.py" in pins) and CONFIG in pins)
        for p,v in pins.items():
            need(digest(checked_path(p))==sha256(z.read(p)).hexdigest()==v)
        runtime=json.loads(z.read("runtime.json"))
        need(sha256(z.read("parent_review.md")).hexdigest()==q["parent_result_sha256"])
    need(Path(sys.executable).resolve()==Path(runtime["executable"]).resolve() and digest(Path(sys.executable))==runtime["sha256"]
         and sys.version==runtime["version"] and sqlite3.sqlite_version==runtime["sqlite"])
    for p in ("tools/__init__.py","src/__init__.py","src/corpus/__init__.py","src/statistics/__init__.py"):
        need(not (ROOT/p).exists() or p in pins or (ROOT/p).read_bytes()==b"")
    sys.path.insert(0,str(ROOT))
    import tools
    need(list(tools.__path__)==[str(ROOT/"tools")])
    from tools.review_completion import parse_methods_review
    rv=parse_methods_review(RID,(ARCHIVE/"TECHNICAL_REVIEW.md").read_bytes())
    need(rv.verdict==ack["disposition"]=="PROCEED AS FROZEN")
    need(list(rv.mandatory_conditions)==grant["conditions"] and len(grant["evidence"])==len(grant["conditions"]))
    for row in grant["evidence"]:
        need(digest(checked_path(row["path"]))==row["sha256"])
    import numpy,lxml
    need(numpy.__version__==runtime["numpy"] and lxml.__version__==runtime["lxml"])
    return eid,runtime


def preflight(config):
    checked=[]
    for label,key in (("source","source_sha256"),("widths","width_sha256"),("reference","reference_sha256"),("allocation","allocation_sha256")):
        path=checked_path(config[label])
        if not path.is_file():
            checked.append("missing")
        elif digest(path)!=config[key]:
            checked.append("mismatch")
        else:
            checked.append("match")
    if "mismatch" in checked:
        LEDGER.mkdir(parents=True,exist_ok=False)
        seal(LEDGER/"prestart.terminal",{"status":"content_digest_mismatch"})
        raise ValueError("permanent input mismatch")
    need("missing" not in checked)


def launch(mode):
    need(mode in MODES)
    eid,runtime=gate()
    config=read(ROOT/CONFIG)
    folder=ROOT/"results"/eid
    pub,priv=folder/"public",folder/"custody"
    if mode=="custody":
        need(not LEDGER.exists() and not folder.exists())
        preflight(config)
        LEDGER.mkdir(parents=True,exist_ok=False)
        seal(LEDGER/"global.start",{"registered_id":eid,"request":RID})
        folder.mkdir();pub.mkdir();priv.mkdir()
    need(read(LEDGER/"global.start")==dict(registered_id=eid,request=RID))
    for previous in MODES[:MODES.index(mode)]:
        need(read(LEDGER/(previous+".done"))["public"]==digest(pub/(previous+".json")))
    seal(LEDGER/(mode+".start"),{"stage":mode})
    try:
        from tools.monitored_study_pass import run
        from tools import vitruvius_tech_trial as old
        def work():
            if mode=="custody":
                old.custody(priv,ROOT,config)
                old.put(pub/"custody.json",{n:old.sha(priv/(n+".json")) for n in old.FILES["custody"]})
            else:
                old.stage(mode,priv,pub,ROOT,runtime)
            return {"public":digest(pub/(mode+".json"))}
        run(LEDGER,mode,work,cpu_cap=120,memory_cap=512*1024**2)
        seal(LEDGER/(mode+".done"),read(LEDGER/(mode+".json")))
    except Exception:
        seal(LEDGER/(mode+".terminal"),{"stage":"failed"})
        raise


if __name__=="__main__":
    try:launch(*sys.argv[1:])
    except Exception:raise SystemExit("gate_or_stage_refused")

