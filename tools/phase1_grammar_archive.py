"""Byte-copy finished scientific outputs; describe decisions from the frozen calls and audit."""
from collections import Counter
import json
from pathlib import Path
from shutil import copyfile
from tools.phase1_grammar_historical_transport import CAPTURE,PREP,REPO,REC,ROOT,digest,read,save
from tools.phase1_grammar_reporting import account


def main():
    for name in ("producer","audit"):
        assert read(CAPTURE/(name+".exit.json"))["exit"]==0
        assert (PREP/(name+".started")).is_file() and not (PREP/(name+".fault.json")).exists()
    scratch=ROOT/"tmp/e2405_r02_synthetic"
    assert {p.relative_to(scratch).as_posix():digest(p) for p in scratch.rglob("*") if p.is_file()}==read(CAPTURE/"scratch_before.json")
    base=CAPTURE.parent/"output"
    base.mkdir(exist_ok=False)
    pins={}
    for p in sorted(PREP.rglob("*")):
        if p.is_file():
            rel=p.relative_to(PREP)
            dest=base/rel;dest.parent.mkdir(parents=True,exist_ok=True)
            copyfile(p,dest);pins[str(rel.as_posix())]=digest(dest);assert digest(p)==digest(dest)
    size=sum(p.stat().st_size for p in base.rglob("*") if p.is_file())
    assert size<32*1024**2
    save(CAPTURE.parent/"output_manifest.json",dict(files=pins,total_bytes=size,root=str(ROOT),
         original=digest(REPO/REC/"GRAMMAR_REVIEW.md"),conditions=digest(REPO/REC/"conditions_verified.json")))
    details=account(base)
    save(CAPTURE.parent/"reporting_account.json",details)
    audit=read(base/"audit.json")
    print("nominations",details["nominated"],"confused",details["confused_nominations"],"bytes",size)
    for r in audit["rows"]:
        if r["view"]=="renamed":continue
        print(r["view"],r["family"],{m:[n.get(k,0) for k in ("present_correct","present_wrong","absent_wrong")]
              for m,n in r["counts"].items()},r["criterion"])
    print("causes",Counter(r["reason"] for r in details["tasks"] if r["view"]=="primary"))
    print("view agreement",Counter(r["primary_ranks_agree"] for r in details["tasks"] if r["view"]=="primary"))
    for name in ("producer","audit"):
        s=read(base/(name+".resources.json"));print(name,s["cpu_seconds"],s["final"]["peak_working_set_bytes"])


if __name__=="__main__":main()
