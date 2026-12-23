"""Bound the errors of two marker rules on previously qualified training junctions."""
import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import marked_line_cutoffs as study
from tools.run_triple_rank_substitutions import install_guard,encode,write

SPEC = "experiments/E2350_MARKED_LINE_CUTOFFS.md"
FILES = (("results/E008/v1/converted_loci.jsonl.gz","b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8"),
         ("results/E1610/producer.json.gz","94c99ea9a115d8a6823846f222873fe403515db427e65b6f620c66c41d5b7589"),
         ("data/metadata/folio_split.json","8bbc9d6aa1cb718e4f18b1af2ad3a07368d9aa0542d95e99d318ace087c5006e"))
VIEWS = ("ZL_EVA","IT_EVA")


def project(raw, prior, split):
    labels, tails = {}, {}
    for v in VIEWS:
        data = prior["ledgers"][v]
        tails[v] = {r["locus"]:r for r in data["lines"]}
        marks = {}
        for q in data["qualified"]:
            a,b = q["left"],q["right"]
            g,p = q["group"],q["page"]
            assert split[g]["split"]=="train" and p in split[g]["pages"]
            if g in ("f1","f116") or "f111r.14" in (a,b):
                continue
            rec = data["edges"][a]
            assert rec["disposition"]==q["category"] and rec["edge"]["next_locus"]==b
            assert q["category"] in ("MARKED","ORDINARY") and a not in marks
            marks[a] = g,p,b,q["category"]=="MARKED"
        labels[v] = marks
    books = {v:{} for v in VIEWS}
    for line in raw.splitlines():
        row=json.loads(line)
        assert row["split"]=="train" and split[row["folio_group"]]["split"]=="train"
        if not row["view"].endswith("|strict-v1"):
            continue
        v,loc=row["source"]+"_EVA",row["locus_id"]
        if loc not in labels[v]:
            continue
        g,p,next_loc,marked = labels[v][loc]
        old=tails[v][loc]
        assert (row["folio_group"],loc.rsplit(".",1)[0])==(g,p)==(old["group"],old["page"])
        assert all(row[k]==val for k,val in old["source"].items())
        words,units,spans=row["tokens"],row["units"],row["spans"]
        assert len(words)==len(units)==len(spans)==old["words"]+1
        assert hashlib.sha256(encode(words[1:])+b"\n").hexdigest()==old["tail_sha256"]
        for word,us,ps in zip(words,units,spans,strict=True):
            end=0
            assert len(us)==len(ps)>0
            for u,span in zip(us,ps,strict=True):
                assert span["code"]==u and span["start"]==end<span["end"]<=len(word)
                end=span["end"]
            assert end==len(word)
        typed=Counter("".join(words))
        grouped=Counter(u for us in units for u in us)
        assert " " not in typed and " " not in grouped and loc not in books[v]
        typed[" "]=grouped[" "]=len(words)-1
        books[v][loc]=(g,p,next_loc,marked,words[-1],typed,grouped)
    assert all(set(books[v])==set(labels[v]) for v in VIEWS)
    return books


def run(phase,freeze):
    start=time.monotonic()
    audit=phase=="auditor"
    for file in (SPEC,"tools/run_marked_line_cutoffs.py","src/statistics/marked_line_cutoffs.py",
                 "tools/run_triple_rank_substitutions.py","tools/profile_cell_runner.py"):
        assert (ROOT/file).read_bytes()==subprocess.check_output(["git","show",freeze+":"+file])
    out=ROOT/"results/E2350"
    out.mkdir(exist_ok=True)
    allow=set()
    install_guard(SPEC,out,allow,set())
    write(out/(phase+"_started.json"),dict(freeze=freeze))
    inputs=[]
    with (out/(phase+"_passes.jsonl")).open("xb") as log:
        for i,(file,h) in enumerate(FILES):
            log.write(encode([file,h])+b"\n")
            log.flush()
            path=ROOT/file
            allow.add(path)
            try:
                raw=path.read_bytes()
            finally:
                allow.remove(path)
            assert hashlib.sha256(raw).hexdigest()==h
            if i<2:
                raw=gzip.decompress(raw)
            inputs.append(raw if i==0 else json.loads(raw))
    books=project(*inputs)
    both=set.intersection(*(set(b) for b in books.values()))
    common={k for k in both if books[VIEWS[0]][k][:4]==books[VIEWS[1]][k][:4]}
    results=dict(overlap=len(both),common=len(common),panels={})
    for v,book in books.items():
        for tag,selection in (("all",book),("common",common)):
            for unit,idx in (("typed",5),("grouped",6)):
                pages=defaultdict(list)
                for k in sorted(selection):
                    g,p,nxt,marked,last,*_=book[k]
                    pages[g,p].append((k,marked,book[k][idx],last))
                summaries,proof={},{}
                for gp,rows in sorted(pages.items()):
                    sums,cert=study.evaluate_page(rows,audit)
                    summaries[gp]=sums
                    proof[gp[1]]=dict(group=gp[0],sums=sums,match=cert)
                key="_".join([v,tag,unit])
                write(out/(phase+"_"+key+".json"),proof)
                results["panels"][key]=study.summarize(summaries)
                if time.monotonic()-start>300:raise TimeoutError("phase cap")
    write(out/(phase+"_summary.json"),results)
    if audit:assert encode(results)==(out/"producer_summary.json").read_bytes()
    write(out/(phase+"_receipt.json"),dict(freeze=freeze,seconds=round(time.monotonic()-start,2),
                                          sha256=hashlib.sha256(encode(results)).hexdigest()))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("phase",choices=("producer","auditor"))
    parser.add_argument("freeze")
    a=parser.parse_args()
    run(a.phase,a.freeze)
