"""Score page mark subsets with word odds learned strictly outside the held group."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.run_marked_line_cutoffs import FILES,VIEWS,project,install_guard,write,encode
from src.statistics import hidden_paragraph_marks as study

SPEC="experiments/E2351_HIDDEN_PARAGRAPH_MARKS.md"


def compare(left,right):
    if isinstance(left,dict):
        assert left.keys()==right.keys()
        for key in left:compare(left[key],right[key])
    elif isinstance(left,list):
        assert len(left)==len(right)
        for a,b in zip(left,right,strict=True):compare(a,b)
    elif isinstance(left,float):
        assert abs(left-right)<1e-7
    else:
        assert left==right


def run(phase,freeze):
    start=time.monotonic()
    for f in (SPEC,"tools/run_hidden_paragraph_marks.py","src/statistics/hidden_paragraph_marks.py",
              "tools/run_marked_line_cutoffs.py","tools/profile_cell_runner.py","tools/run_triple_rank_substitutions.py"):
        assert (ROOT/f).read_bytes()==subprocess.check_output(["git","show",freeze+":"+f])
    audit=phase=="auditor"
    out=ROOT/"results/E2351"
    out.mkdir(exist_ok=True)
    allow=set()
    install_guard(SPEC,out,allow,set())
    write(out/(phase+"_started.json"),dict(freeze=freeze))
    args=[]
    with (out/(phase+"_passes.jsonl")).open("xb") as journal:
        for i,(f,h) in enumerate(FILES):
            journal.write(encode([f,h])+b"\n")
            journal.flush()
            path=ROOT/f
            allow.add(path)
            try:raw=path.read_bytes()
            finally:allow.remove(path)
            assert hashlib.sha256(raw).hexdigest()==h
            if i<2:raw=gzip.decompress(raw)
            args.append(raw if i==0 else json.loads(raw))
    books=project(*args)
    both=set.intersection(*(set(b) for b in books.values()))
    common={loc for loc in both if books[VIEWS[0]][loc][:4]==books[VIEWS[1]][loc][:4]}
    def seal(name,obj):
        write(out/(phase+"_"+name+".json"),obj)
        if audit:compare(obj,json.loads((out/("producer_"+name+".json")).read_bytes()))
        if time.monotonic()-start>300:raise TimeoutError("phase cap")
    result={}
    for view,book in books.items():
        for scope,roster in (("common",common),("all",book)):
            for units,idx in (("typed",5),("grouped",6)):
                key="_".join((view,scope,units))
                pages=study.panel(book,roster,idx,audit)
                seal(key,pages)
                result[key]=study.summarize(pages)
    seal("summary",result)
    write(out/(phase+"_receipt.json"),dict(freeze=freeze,sha256=hashlib.sha256(encode(result)).hexdigest(),
                                          seconds=round(time.monotonic()-start,2)))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=["producer","auditor"])
    p.add_argument("freeze")
    a=p.parse_args()
    run(a.phase,a.freeze)
