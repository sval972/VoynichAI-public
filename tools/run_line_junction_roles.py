"""Audit the original TRAIN source strings preserved in a derived FSG archive."""
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import fsg_line_fragments as fg,line_fragment_words as eva, line_junction_roles as roles
from tools.run_leaf_return_process import encode,write,install_guard
from tools.run_positional_captions import FILES

SPEC="experiments/E2345_LINE_JUNCTION_ROLES.md"
FSG=("results/E2261/producer_projection.json.gz","def2c8827ba5125664f596269873c8b1740480f08cb42a79744202b5eca86875")


def run(phase,freeze):
    start=time.monotonic()
    assert phase in ("producer","auditor")
    audit=phase=="auditor"
    assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
    for name in (SPEC,"src/statistics/line_junction_roles.py","tools/run_line_junction_roles.py","src/statistics/fsg_line_fragments.py",
                 "src/statistics/line_fragment_words.py","src/statistics/fsg_dictionary.py",
                 "src/statistics/page_turn_repetition.py","src/corpus/ivtff.py","src/corpus/train_label_prose.py",
                 "tools/profile_cell_runner.py","tools/run_positional_captions.py"):
        assert (ROOT/name).read_bytes()==subprocess.check_output(["git","show",freeze+":"+name])
    out=ROOT/"results/E2345"
    out.mkdir(parents=True,exist_ok=True)
    allowed=set()
    install_guard(SPEC,out,allowed,set())
    write(out/(phase+"_started.json"),dict(freeze=freeze))
    seal=hashlib.sha256()
    def save(v,result):
        content=encode(result)
        write(out/(phase+"_"+v+".json"),result)
        if audit:
            assert (out/("producer_"+v+".json")).read_bytes()==content
        seal.update(content)
        assert time.monotonic()-start<300
    with (out/(phase+"_admissions.jsonl")).open("xb") as log:
        def admit(record,decoded=False):
            name,h=record
            path=ROOT/name
            log.write(encode(dict(path=name,sha256=h,decoded=decoded))+b"\n")
            log.flush()
            allowed.add(path)
            try:
                raw=path.read_bytes()
            finally:
                allowed.remove(path)
            if decoded:
                raw=gzip.decompress(raw)
            assert hashlib.sha256(raw).hexdigest()==h
            return raw
        split=json.loads(admit(FILES[1]))
        ledger=json.loads(admit(FSG,True))
        assert len(ledger)==1862
        fsg=fg.collect(ledger,split,audit)
        rows=[json.loads(x) for x in gzip.decompress(admit(FILES[0])).splitlines()]
        assert len(rows)==5464
    views=eva.collect(rows,split)
    views["FSG"]=fsg
    eligible={v:roles.pools(frame)[2] for v,frame in views.items()}
    common=set.intersection(*eligible.values())
    summaries={}
    for v in ("FSG","AGREE","ZL","IT"):
        for tag,roster in (("common",common),("all",eligible[v])):
            m=roles.measures(views[v],roster,audit)
            save(v+"_"+tag,m)
            summaries[v+"_"+tag]={k:m[k] for k in ("n","groups","rates","mobile","mobile_groups","mobile_residual")}
    save("summary",summaries)
    write(out/(phase+"_receipt.json"),dict(freeze=freeze,sha256=seal.hexdigest(),seconds=round(time.monotonic()-start,2)))
    print({k:[v["n"],v["mobile"],v["rates"]] for k,v in summaries.items() if k.endswith("_common")})


if __name__=="__main__":
    run(*sys.argv[1:])
