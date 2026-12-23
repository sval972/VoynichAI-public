"""Frozen rhyme-control gate followed by manuscript comparisons where qualified."""
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import line_ending_alternation as study
from tools.run_positional_captions import FILES
from tools.run_leaf_return_process import encode,write,install_guard

SPEC="experiments/E2341_LINE_ENDING_ALTERNATION.md"


def run(phase,freeze,digest):
    assert phase in ("producer","auditor")
    audit = phase=="auditor"
    assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
    for name in (SPEC,"tools/run_line_ending_alternation.py","src/statistics/line_ending_alternation.py",
                 "src/statistics/page_turn_repetition.py","src/corpus/train_label_prose.py","src/corpus/ivtff.py",
                 "tools/run_positional_captions.py","tools/profile_cell_runner.py"):
        assert (ROOT/name).read_bytes()==subprocess.check_output(["git","show",freeze+":"+name])
    out=ROOT/"results/E2341"
    out.mkdir(parents=True,exist_ok=True)
    allowed=set()
    install_guard(SPEC,out,allowed,set())
    write(out/(phase+"_started.json"),dict(freeze=freeze,ebook_sha256=digest))
    begin=time.monotonic()
    seal=hashlib.sha256()
    def save(name,value):
        content=encode(value)
        write(out/(phase+"_"+name+".json"),value)
        if audit:
            assert (out/("producer_"+name+".json")).read_bytes()==content
        seal.update(content)
        if time.monotonic()-begin>300:
            raise TimeoutError("five minutes")
    with (out/(phase+"_admissions.jsonl")).open("xb") as log:
        def admit(file):
            path,h=file
            log.write(encode(file)+b"\n")
            log.flush()
            p=ROOT/path
            allowed.add(p)
            try:
                raw=p.read_bytes()
            finally:
                allowed.remove(p)
            assert hashlib.sha256(raw).hexdigest()==h
            return raw
        owned=admit(("literature/raw/E2341/ebook.txt",digest))
        a,s,x=study.poem_windows(owned)
        anchored,sliding=study.study(a,audit),study.study(s,audit)
        save("historical",dict(anchored=anchored,sliding=sliding,excluded=x))
        gap=sliding.get("observed",{}).get("gaps",{}).get("alternate",[0,0])
        ok=sliding["n"]>=60 and gap[0]>=.03 and gap[1]>=.02
        print("Sonnets",sliding["n"],gap)
        if ok:
            split=json.loads(admit(FILES[1]))
            rows=[json.loads(line) for line in gzip.decompress(admit(FILES[0])).splitlines()]
            assert len(rows)==5464
            all_views=study.native(rows,split)
            for v in ("AGREE","ZL","IT"):
                m=study.study(study.group_native(all_views[v]),audit)
                save(v,dict(measurement=m,windows=[list(k) for k in sorted(all_views[v])]))
                print(v,m["n"],m["windows"],m["observed"].get("gaps"))
    write(out/(phase+"_receipt.json"),dict(freeze=freeze,sha256=seal.hexdigest(),calibrated=ok,
                                           seconds=round(time.monotonic()-begin,2)))


if __name__=="__main__":
    run(*sys.argv[1:])
