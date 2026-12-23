"""Transport the frozen exposed rehearsal into a fresh root, checking partial bytes first."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

from tools import paired_law_practice as frozen
from tools.monitored_study_pass import run

ROOT=Path.cwd()
REL=frozen.BASE
OLD=ROOT/REL
FRESH=ROOT/"tmp/paired_law_funded_20261213"
FREEZE="1fdcaa1861"


def hashed(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    if not __debug__ or not sys.dont_write_bytecode:
        raise SystemExit("Replay requires -B and active assertions")
    from tools import paired_law_tiny
    names=sorted({Path(m.__file__).resolve().relative_to(ROOT).as_posix()
                  for n,m in sys.modules.items() if n.startswith(("tools.","src.")) and getattr(m,"__file__",None)})
    for name in names:
        subprocess.run(["git","diff","--quiet",FREEZE,"--",name],check=True)
    checkpoint={}
    for name,pin in {
        "paired_law_resources/practice.started":"8861b40cc4d636c318b772d272b0e5d0b9911d2c39412d88024b1e8a488bfba3",
        "paired_law_practice/historical.json":"0c6504d45d254fd939c7a80bf2d7663dffae4c4269695507b0755dbc11f0a17f",
        "paired_law_practice/invented.jsonl":"d4b6db2cd29614ca19d1900a54811671a00e8dd54fc3860f210d5c8f2ab82e59",
    }.items():
        raw=(OLD/name).read_bytes()
        assert hashed(raw)==pin
        checkpoint[name]=raw
    hist=checkpoint["paired_law_practice/historical.json"]
    partial=checkpoint["paired_law_practice/invented.jsonl"]
    assert partial.endswith(b"\n") and 0<partial.count(b"\n")<100
    count=partial.count(b"\n")
    FRESH.mkdir(exist_ok=False)
    for rel in [REL/"shared_grade_layout.json",*(frozen.c.BOX/(s+".json") for s in (*frozen.PINS,"first"))]:
        path=FRESH/rel
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes((ROOT/rel).read_bytes())
    os.chdir(FRESH)
    producer=frozen.synthetic
    def before_seed(i,*args):
        if i==0:
            assert (REL/"paired_law_practice/historical.json").read_bytes()==hist,"historical checkpoint diverged"
        if i==count:
            assert (REL/"paired_law_practice/invented.jsonl").read_bytes()==partial,"invented checkpoint diverged"
            evidence=dict(freeze=FREEZE,source_modules=names,completed_records=count,
                          historical_sha256=hashed(hist),invented_sha256=hashed(partial))
            (REL/"checkpoint_match.json").write_text(json.dumps(evidence,indent=1))
        return producer(i,*args)
    frozen.synthetic=before_seed
    box=REL/"paired_law_resources"
    box.mkdir(exist_ok=False)
    run(box,"practice",frozen.main,cpu_cap=1600,memory_cap=512*1024**2)


if __name__=="__main__":main()
