"""Compare independent layouts of the same readable words, saving each held group."""
from pathlib import Path
import argparse,gzip,hashlib,json,subprocess,sys,time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.run_invariant_hidden_pairs import SOURCES,HASHES,HISTORICAL,encode,write,install_guard
from src.statistics import reflow_hidden_context as study,hidden_word_context as hidden

SPEC="experiments/E2277_REFLOW_HIDDEN_CONTEXT.md"
MODULES=[SPEC,"tools/run_reflow_hidden_context.py","tools/run_invariant_hidden_pairs.py",
         "src/statistics/reflow_hidden_context.py","src/statistics/hidden_word_context.py",
         "src/statistics/readable_hidden_context.py","src/statistics/lemma_control.py",
         "src/statistics/leaf_pairing.py","src/statistics/leaf_return_process.py",
         "tools/run_leaf_return_process.py","tools/profile_cell_runner.py","tools/run_triple_rank_substitutions.py",
         "src/statistics/triple_rank_substitutions.py","tools/run_annotated_substitution_surplus.py"]


def run(phase,corpus,freeze,owned):
    start=time.monotonic()
    root=ROOT/("results/preparation/20261123_reflow" if owned else "results/E2277")
    out=root/corpus
    out.mkdir(parents=True,exist_ok=True)
    if not owned:
        assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
        for f in MODULES:assert (ROOT/f).read_bytes()==subprocess.check_output(["git","show",freeze+":"+f])
    allowed=set()
    install_guard(SPEC,out,allowed,set())
    def read(p):
        allowed.add(p)
        try:return p.read_bytes()
        finally:allowed.remove(p)
    audit=phase=="auditor"
    def save(key,value):
        data=encode(value)
        write(out/(phase+"_"+key+".json"),value)
        if audit:assert data==(out/("producer_"+key+".json")).read_bytes()
    write(out/(phase+"_started.json"),dict(freeze=freeze))
    if corpus=="geometry":
        if owned:
            base=root/"fixtures"/"layout"
            paths=[base/p for p in ("ledger.gz","profile.gz","split.json","metadata.gz")]
            hashes=json.loads(read(base/"hashes.json"))
        else:
            paths=[ROOT/p for p in SOURCES]
            hashes=HASHES
    elif owned:
        base=root/"fixtures"/corpus
        paths=[base/"fixture.conllu"]
        hashes=[read(base/"hash.txt").decode().strip()]
    else:
        path,h=HISTORICAL[corpus]
        paths,hashes=[ROOT/path],[h]
    if owned:assert not set(hashes)&(set(HASHES)|{h for p,h in HISTORICAL.values()})
    args=[]
    with (out/(phase+"_admissions.jsonl")).open("xb") as log:
        for i,(p,h) in enumerate(zip(paths,hashes,strict=True)):
            log.write(encode([p.relative_to(ROOT).as_posix(),h])+b"\n");log.flush()
            data=read(p)
            if corpus=="geometry" and i==0:data=gzip.decompress(data)
            assert hashlib.sha256(data).hexdigest()==h
            if corpus=="geometry":
                if i in (1,3):data=gzip.decompress(data)
                data=[json.loads(s) for s in data.splitlines()] if i==3 else json.loads(data)
            args.append(data)
    if corpus=="geometry":
        if not owned:assert len(args[0])==1862 and len(args[3])==11039
        result,info=study.geometry(*args,owned)
        save("eligibility",info)
    else:
        layout_raw=read(root/"geometry"/(phase+"_result.json"))
        rec=json.loads(read(root/"geometry"/(phase+"_receipt.json")))
        assert hashlib.sha256(layout_raw).hexdigest()==rec["sha256"] and rec["freeze"]==freeze
        layout=json.loads(layout_raw)
        tokens,info=study.source(args[0],"owned" if owned else corpus)
        save("source",info)
        result={}
        for v,grid in sorted(layout.items()):
            books,details,offsets=study.pages(tokens,grid)
            save(v+"_passages",offsets)
            groups={}
            for g in sorted(grid):
                fits=[hidden.Fit(b,g) for b in books]
                groups[g]=[study.face(*details[g,side],fits,audit) for side in "rv"]
                save(v+"_"+g,groups[g])
                if time.monotonic()-start>1200:raise TimeoutError("20 minute phase cap")
            result[v]=study.evaluate(groups,2277000+study.leaf_pairing.VIEWS.index(v))
    save("result",result)
    write(out/(phase+"_receipt.json"),dict(sha256=hashlib.sha256(encode(result)).hexdigest(),freeze=freeze,seconds=round(time.monotonic()-start,2)))
    print(corpus,phase,list(result) if corpus=="geometry" else {v:p["status"] for v,p in result.items()})


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=("producer","auditor"))
    p.add_argument("corpus",choices=("geometry","Latin","Gothic"))
    p.add_argument("--freeze",default="invented")
    p.add_argument("--owned",action="store_true")
    a=p.parse_args()
    run(a.phase,a.corpus,a.freeze,a.owned)
