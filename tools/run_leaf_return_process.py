"""Compare frequency and recency with identical vocabulary introductions."""
from pathlib import Path
import argparse,gzip,json,hashlib,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.run_triple_rank_substitutions import SOURCES as OLD_SOURCES,HASHES as OLD_HASHES,encode,write
from tools.profile_cell_runner import install_guard
from src.statistics import leaf_pairing as study, leaf_return_process as process, leaf_return_evaluation as evaluation
SPEC="experiments/E2272_LEAF_RETURN_PROCESS.md"
SOURCES=(*OLD_SOURCES,"results/E007/v1/metadata_loci.jsonl.gz")
HASHES=(*OLD_HASHES,"59a4bd439826247b87cf7ce09c2f1c038ae7f7be7bd1c11cb7888f307b4e7c02")


def run(phase,freeze,owned):
    start=time.monotonic()
    if owned:
        base=ROOT/"results/preparation/20261123_leaf_returns_v2"/owned
        files=[base/f for f in ("ledger.gz","profile.gz","split.json","metadata.gz")]
        hashes=json.loads((base/"hashes.json").read_bytes())
        assert not set(hashes)&set(HASHES)
        out=base/"out"
    else:
        assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
        for name in (SPEC,"src/statistics/leaf_pairing.py","src/statistics/triple_rank_substitutions.py","tools/run_leaf_return_process.py","src/statistics/leaf_return_process.py","src/statistics/open_mark_complement.py","src/statistics/leaf_return_evaluation.py","src/statistics/leaf_word_generation.py","src/statistics/leaf_word_evaluation.py","tools/run_triple_rank_substitutions.py","tools/profile_cell_runner.py"):
            assert (ROOT/name).read_bytes()==subprocess.check_output(["git","show",freeze+":"+name])
        files=[ROOT/p for p in SOURCES]
        hashes=HASHES
        out=ROOT/"results/E2272"
    out.mkdir(parents=True,exist_ok=True)
    audit=phase=="auditor"
    allowed=set()
    install_guard(SPEC,out,allowed,set())
    write(out/(phase+"_started.json"),dict(freeze=freeze))
    args=[]
    with (out/(phase+"_admissions.jsonl")).open("xb") as journal:
        for i,(f,h) in enumerate(zip(files,hashes,strict=True)):
            journal.write(encode([f.relative_to(ROOT).as_posix(),h])+b"\n")
            journal.flush()
            allowed.add(f)
            try:raw=f.read_bytes()
            finally:allowed.remove(f)
            if i==0:raw=gzip.decompress(raw)
            assert hashlib.sha256(raw).hexdigest()==h
            if i in (1,3):raw=gzip.decompress(raw)
            args.append([json.loads(line) for line in raw.splitlines()] if i==3 else json.loads(raw))
    if not owned:
        assert len(args[3])==11039 and len(args[0])==1862
    leaves,log=study.select(*args,owned=bool(owned))
    books={}
    for v in study.VIEWS:
        books[v],gaps=process.ordered_rows(args[0],args[1],leaves[v],v)
        log[v]["skipped_numeric_loci"]={g+s:n for (g,s),n in gaps.items()}
    del args
    write(out/(phase+"_eligibility.json"),log)
    result={}
    for v in study.VIEWS:
        panels=[]
        for names in study.blocks(leaves[v],local=True):
            def checkpoint(leaf,val):
                key=f"{v}_{leaf}.json.gz"
                data=encode(val)
                with (out/(phase+"_"+key)).open("xb") as f:
                    f.write(gzip.compress(data,mtime=0))
                if audit:assert data==gzip.decompress((out/("producer_"+key)).read_bytes())
                if time.monotonic()-start>1800:raise TimeoutError("phase cap")
            panel=evaluation.stratum(books[v],names,v,audit,checkpoint)
            panels.append(panel)
        result[v]=evaluation.evaluate({g:r for p in panels for g,r in p.items()})
    write(out/(phase+"_summary.json"),result)
    if audit:
        assert encode(result)==(out/"producer_summary.json").read_bytes() and encode(log)==(out/"producer_eligibility.json").read_bytes()
    write(out/(phase+"_receipt.json"),dict(status="PASS",freeze=freeze,sha256=hashlib.sha256(encode(result)).hexdigest(),seconds=round(time.monotonic()-start,2)))
    print({k:v["status"] for k,v in result.items()})


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=("producer","auditor"))
    p.add_argument("--owned",choices=("bursts","cycle"))
    p.add_argument("--freeze",default="invented")
    a=p.parse_args()
    run(a.phase,a.freeze,a.owned)
