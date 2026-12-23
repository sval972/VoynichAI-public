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
from src.statistics import hidden_line_breaks as study
from tools.run_leaf_return_process import encode,write,install_guard
from tools.run_positional_captions import FILES

SPEC="experiments/E2346_HIDDEN_LINE_BREAKS.md"
FSG=("results/E2261/producer_projection.json.gz","def2c8827ba5125664f596269873c8b1740480f08cb42a79744202b5eca86875")


def run(phase,freeze):
    start=time.monotonic()
    assert phase in ("producer","auditor")
    audit=phase=="auditor"
    assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
    for name in (SPEC,"src/statistics/hidden_line_breaks.py","tools/run_hidden_line_breaks.py","src/statistics/fsg_line_fragments.py",
                 "src/statistics/line_fragment_words.py","src/statistics/fsg_dictionary.py",
                 "src/statistics/page_turn_repetition.py","src/corpus/ivtff.py","src/corpus/train_label_prose.py",
                 "tools/profile_cell_runner.py","tools/run_positional_captions.py"):
        assert (ROOT/name).read_bytes()==subprocess.check_output(["git","show",freeze+":"+name])
    out=ROOT/"results/E2346"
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
        rows=[json.loads(x) for x in gzip.decompress(admit(FILES[0])).splitlines()]
        assert len(rows)==5464
    views=study.inputs(ledger,rows,split,audit)
    shared=set.intersection(*(set(v) for v in views.values()))
    common={}
    for v,data in views.items():
        predictions=study.predict(data,audit)
        # Save phase-specific numerical margins. Compare with tolerance across distinct solvers.
        numeric=[[list(k),p] for k,p in sorted(predictions.items())]
        write(out/(phase+"_"+v+"_margins.json"),numeric)
        if audit:
            old=json.loads((out/("producer_"+v+"_margins.json")).read_bytes())
            assert len(old)==len(numeric)
            for (k,x),(j,y) in zip(old,numeric):
                assert k==j and all(abs(a-b)<=1e-6 and (a>0)==(b>0) and (a<0)==(b<0)
                                    for a,b in zip(sum(x,[]),sum(y,[])))
        common[v]=study.performance(predictions,shared)
        result=dict(common=common[v],all=study.performance(predictions,set(data)))
        write(out/(phase+"_"+v+".json"),result)
        seal.update(encode(result))
        assert time.monotonic()-start<300
    write(out/(phase+"_receipt.json"),dict(freeze=freeze,sha256=seal.hexdigest(),seconds=round(time.monotonic()-start,2)))
    print({v:[r["n"],r["groups"],r["rates"]] for v,r in common.items()})


if __name__=="__main__":
    run(*sys.argv[1:])
