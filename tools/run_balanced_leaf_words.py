"""Whole-word affinity at equal opportunities in all four manuscript faces."""
from pathlib import Path
import argparse,gzip,json,hashlib,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.run_triple_rank_substitutions import SOURCES as OLD_SOURCES,HASHES as OLD_HASHES,encode,write
from tools.profile_cell_runner import install_guard
from src.statistics import leaf_pairing as study, balanced_leaf_words as balanced
SPEC="experiments/E2270_BALANCED_LEAF_WORDS.md"
SOURCES=(*OLD_SOURCES,"results/E007/v1/metadata_loci.jsonl.gz")
HASHES=(*OLD_HASHES,"59a4bd439826247b87cf7ce09c2f1c038ae7f7be7bd1c11cb7888f307b4e7c02")


def run(phase,freeze,owned):
    start=time.monotonic()
    if owned:
        base=ROOT/"results/preparation/20261123_balanced_leaf"/owned
        files=[base/f for f in ("ledger.gz","profile.gz","split.json","metadata.gz")]
        hashes=json.loads((base/"hashes.json").read_bytes())
        assert not set(hashes)&set(HASHES)
        out=base/"out"
    else:
        assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
        for name in (SPEC,"src/statistics/leaf_pairing.py","src/statistics/triple_rank_substitutions.py","tools/run_balanced_leaf_words.py","src/statistics/balanced_leaf_words.py","tools/run_triple_rank_substitutions.py","tools/profile_cell_runner.py"):
            assert (ROOT/name).read_bytes()==subprocess.check_output(["git","show",freeze+":"+name])
        files=[ROOT/p for p in SOURCES]
        hashes=HASHES
        out=ROOT/"results/E2270"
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
    books={v:balanced.counts(args[0],args[1],leaves[v],v) for v in study.VIEWS}
    del args
    write(out/(phase+"_eligibility.json"),log)
    result={}
    for v in study.VIEWS:
        for mode in balanced.MODES:
            strata=[]
            for n,names in enumerate(study.blocks(leaves[v],local=True)):
                seed=f"E2270/{v}/{mode}/"+"/".join(names)
                val=balanced.stratum(names,books[v],mode,seed,audit)
                strata.append(val)
                key=f"{v}_{mode}_{n}.json.gz"
                payload=encode(val)
                with (out/(phase+"_"+key)).open("xb") as f:
                    f.write(gzip.compress(payload,mtime=0))
                if audit:
                    assert payload==gzip.decompress((out/("producer_"+key)).read_bytes())
                if time.monotonic()-start>600:raise TimeoutError("phase cap")
            result[v+"/"+mode]=balanced.assess(strata)
    write(out/(phase+"_summary.json"),result)
    if audit:
        assert encode(result)==(out/"producer_summary.json").read_bytes() and encode(log)==(out/"producer_eligibility.json").read_bytes()
    write(out/(phase+"_receipt.json"),dict(status="PASS",freeze=freeze,sha256=hashlib.sha256(encode(result)).hexdigest(),seconds=round(time.monotonic()-start,2)))
    print({k:v["status"] for k,v in result.items()})


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=("producer","auditor"))
    p.add_argument("--owned",choices=("match","reverse"))
    p.add_argument("--freeze",default="invented")
    a=p.parse_args()
    run(a.phase,a.freeze,a.owned)
