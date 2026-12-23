"""Leave one physical group out and predict complete EVA words from FSG changes."""
from pathlib import Path
import argparse,gzip,hashlib,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.run_triple_rank_substitutions import SOURCES,HASHES,encode,write
from tools.profile_cell_runner import install_guard
from src.statistics import native_rewrite_transfer as study
from src.statistics.triple_rank_substitutions import project
SPEC="experiments/E2266_NATIVE_REWRITE_TRANSFER.md"


def run(phase,freeze,owned):
    start=time.monotonic()
    if owned:
        base=ROOT/"results/preparation/20261123_rewrite"/owned
        sources=[base/f for f in ("ledger.gz","profile.gz","split.json")]
        hashes=json.loads((base/"hashes.json").read_bytes())
        assert not set(HASHES)&set(hashes)
        out=base/"out"
    else:
        assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
        for name in (SPEC,"src/statistics/native_rewrite_transfer.py","src/statistics/triple_rank_substitutions.py","tools/run_native_rewrite_transfer.py","tools/run_triple_rank_substitutions.py","tools/profile_cell_runner.py"):
            assert (ROOT/name).read_bytes()==subprocess.check_output(["git","show",freeze+":"+name])
        sources=[ROOT/p for p in SOURCES]
        hashes=HASHES
        out=ROOT/"results/E2266"
    out.mkdir(parents=True,exist_ok=True)
    audit=phase=="auditor"
    allowed=set()
    install_guard(SPEC,out,allowed,set())
    write(out/(phase+"_started.json"),dict(freeze=freeze))
    bodies=[]
    with (out/(phase+"_inputs.jsonl")).open("xb") as log:
        for i,(p,h) in enumerate(zip(sources,hashes,strict=True)):
            log.write(encode([p.relative_to(ROOT).as_posix(),h])+b"\n")
            log.flush()
            allowed.add(p)
            try:
                data=p.read_bytes()
            finally:
                allowed.remove(p)
            if i==0:data=gzip.decompress(data)
            assert hashlib.sha256(data).hexdigest()==h
            if i==1:data=gzip.decompress(data)
            bodies.append(json.loads(data))
    pages,loss,roster=project(*bodies,owned=bool(owned))
    del bodies
    if not owned:assert loss=={"masked":1,"unequal_counts":179}
    summary={}
    for view,v in enumerate(study.VIEWS[:2]):
        groups={}
        for group in sorted({g for g,p in pages}):
            row=study.evaluate(group,pages,view,audit)
            groups[group]=row
            payload=encode(row)
            name=f"{phase}_{v}_{group}.json.gz"
            with (out/name).open("xb") as f:
                f.write(gzip.compress(payload,mtime=0))
            if audit:
                assert payload==gzip.decompress((out/name.replace("auditor_","producer_",1)).read_bytes())
            if time.monotonic()-start>600:raise TimeoutError("phase cap")
        summary[v]={k:study.summarize(groups,k) for k in ("ALL","ONLY","ONLY_UNSEEN")}
        if not owned:
            assert [summary[v][k]["count"] for k in ("ALL","ONLY")]==[622,262]
    write(out/(phase+"_summary.json"),summary)
    if audit:assert (out/"producer_summary.json").read_bytes()==encode(summary)
    write(out/(phase+"_receipt.json"),dict(status="PASS",freeze=freeze,sha256=hashlib.sha256(encode(summary)).hexdigest(),seconds=round(time.monotonic()-start,3)))
    print({v:summary[v]["ONLY_UNSEEN"]["status"] for v in summary})


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=("producer","auditor"))
    p.add_argument("--owned",choices=("transfer","different"))
    p.add_argument("--freeze",default="invented")
    a=p.parse_args()
    run(a.phase,a.freeze,a.owned)
