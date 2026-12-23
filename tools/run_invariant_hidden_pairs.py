"""Source-bounded paired-list projection and output-only comparison for E2276."""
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
from tools.run_leaf_return_process import SOURCES,HASHES,encode,write,install_guard
from tools.run_annotated_substitution_surplus import SOURCES as HISTORICAL
from src.statistics import invariant_hidden_pairs as study,leaf_pairing,hidden_word_context as hidden
from src.statistics.leaf_return_process import ordered_rows
from src.statistics.readable_hidden_context import project

SPEC="experiments/E2276_INVARIANT_HIDDEN_PAIRS.md"
MODULES=[SPEC,"tools/run_invariant_hidden_pairs.py","src/statistics/invariant_hidden_pairs.py",
         "tools/run_leaf_return_process.py","tools/run_triple_rank_substitutions.py","tools/profile_cell_runner.py",
         "tools/run_annotated_substitution_surplus.py","src/statistics/leaf_pairing.py",
         "src/statistics/leaf_return_process.py","src/statistics/triple_rank_substitutions.py",
         "src/statistics/readable_hidden_context.py","src/statistics/hidden_word_context.py",
         "src/statistics/lemma_control.py","src/statistics/annotated_substitution_surplus.py"]


def run(phase,corpus,freeze,owned):
    start=time.monotonic()
    root=ROOT/("results/preparation/20261123_invariant_names" if owned else "results/E2276")
    if not owned:
        assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
        for f in MODULES:
            assert (ROOT/f).read_bytes()==subprocess.check_output(["git","show",freeze+":"+f])
    out=root/corpus
    out.mkdir(parents=True,exist_ok=True)
    aggregate=corpus=="compare"
    audit=phase=="auditor"
    allowed=set()
    install_guard(SPEC,out,allowed,set())
    write(out/(phase+"_started.json"),dict(freeze=freeze))
    def admit(path):
        allowed.add(path)
        try:return path.read_bytes()
        finally:allowed.remove(path)
    if aggregate:
        panels={}
        for name in ("Latin","Gothic","Voynich"):
            obj=admit(root/name/(phase+"_tables.json.gz"))
            raw=gzip.decompress(obj)
            receipt=json.loads(admit(root/name/(phase+"_receipt.json")))
            assert hashlib.sha256(raw).hexdigest()==receipt["sha256"] and receipt["freeze"]==freeze
            panels.update(json.loads(raw))
        result={v:{name:{key:study.compare(panels[v],panels[name],width,2276000+i*50+j*2+width)
                         for width,key in ((False,"opportunity"),(True,"also_width"))}
                   for j,name in enumerate(("Latin","Gothic"))} for i,v in enumerate(leaf_pairing.VIEWS)}
    else:
        if corpus=="Voynich":
            paths=[ROOT/p for p in SOURCES]
            hashes=HASHES
            if owned:
                base=root/"fixtures"/"uninformative"
                # Synthetic identities reside in the owned input manifest.
                paths=[base/p for p in ("ledger.gz","profile.gz","split.json","metadata.gz")]
                hashes=json.loads(admit(base/"hashes.json"))
        else:
            path,digest=HISTORICAL[corpus]
            if owned:
                base=root/"fixtures"/("literal" if corpus=="Latin" else "tag")
                path=(base/"fixture.conllu").relative_to(ROOT)
                digest=admit(base/"hash.txt").decode().strip()
            paths=[ROOT/path]
            hashes=[digest]
        if owned:assert not set(hashes)&(set(HASHES)|{h for p,h in HISTORICAL.values()})
        args=[]
        with (out/(phase+"_admissions.jsonl")).open("xb") as f:
            for i,(p,h) in enumerate(zip(paths,hashes,strict=True)):
                f.write(encode([p.relative_to(ROOT).as_posix(),h])+b"\n")
                f.flush()
                data=admit(p)
                if corpus=="Voynich" and i==0:data=gzip.decompress(data)
                assert hashlib.sha256(data).hexdigest()==h
                if corpus=="Voynich":
                    if i in (1,3):data=gzip.decompress(data)
                    data=[json.loads(s) for s in data.splitlines()] if i==3 else json.loads(data)
                args.append(data)
        if corpus=="Voynich":
            if not owned:assert len(args[0])==1862 and len(args[3])==11039
            leaves,log=leaf_pairing.select(*args,owned=owned)
            books={v:ordered_rows(args[0],args[1],leaves[v],v)[0] for v in leaf_pairing.VIEWS}
        else:
            annotated,log=project(args[0],"invented" if owned else corpus)
            books={corpus:{k:[[w for w,t in row] for row in rows] for k,rows in annotated.items()}}
        del args
        write(out/(phase+"_projection.json"),log)
        if audit:assert encode(log)==(out/"producer_projection.json").read_bytes()
        result={}
        for v,rows in books.items():
            result[v]={}
            for g in sorted({g for g,s in rows}):
                fit=hidden.Fit(rows,g)
                leaf=[study.face(rows[g,s],fit,audit) for s in "rv"]
                result[v][g]=leaf
                checkpoint=phase+"_"+v+"_"+g+".json.gz"
                with (out/checkpoint).open("xb") as stream:stream.write(gzip.compress(encode(leaf),mtime=0))
                if audit:assert encode(leaf)==gzip.decompress((out/checkpoint.replace("auditor_","producer_",1)).read_bytes())
                if time.monotonic()-start>1200:raise TimeoutError("phase cap")
    raw=encode(result)
    with (out/(phase+"_tables.json.gz")).open("xb") as f:f.write(gzip.compress(raw,mtime=0))
    if audit:assert raw==gzip.decompress((out/"producer_tables.json.gz").read_bytes())
    write(out/(phase+"_receipt.json"),dict(freeze=freeze,sha256=hashlib.sha256(raw).hexdigest(),seconds=round(time.monotonic()-start,2)))
    print(corpus,phase, list(result))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=("producer","auditor"))
    p.add_argument("corpus",choices=("Latin","Gothic","Voynich","compare"))
    p.add_argument("--owned",action="store_true")
    p.add_argument("--freeze",default="invented")
    a=p.parse_args()
    run(a.phase,a.corpus,a.freeze,a.owned)
