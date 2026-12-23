"""Frozen manuscript rank correspondence and placement analysis, group checkpoints."""
from pathlib import Path
import argparse,gzip,hashlib,json,subprocess,sys,time
from fractions import Fraction
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import numpy as np
from src.statistics import triple_rank_substitutions as study
from tools.profile_cell_runner import install_guard
SPEC="experiments/E2265_TRIPLE_RANK_SUBSTITUTIONS.md"
SOURCES=("results/E2261/producer_projection.json.gz","results/E2235/producer.json.gz","data/metadata/folio_split.json")
HASHES=("def2c8827ba5125664f596269873c8b1740480f08cb42a79744202b5eca86875","a2e182c21509f4b2a54a88e6207d5b0f164f90833b4d0b5d3e90a81d9e5074d0","8bbc9d6aa1cb718e4f18b1af2ad3a07368d9aa0542d95e99d318ace087c5006e")


def encode(o):
    return json.dumps(o,sort_keys=True,separators=(",",":"),allow_nan=False).encode()


def write(p,d):
    with p.open("xb") as f:
        f.write(encode(d))


def group_sum(pages):
    return dict(**{k:sum(p[k] for p in pages) for k in ("slots","pairs","rows","mobile")},
                observed=np.sum([p["observed"] for p in pages],axis=0).tolist(),
                expected=[str(sum(Fraction(p["expected"][k]) for p in pages)) for k in range(8)],
                draws=sum(p["draws"] for p in pages).tolist())


def run(phase,freeze,owned):
    start=time.monotonic()
    if owned:
        base=ROOT/"results/preparation/20261123_triple_rank"/owned
        sources=[base/f for f in ("ledger.gz","profile.gz","split.json")]
        hashes=json.loads((base/"hashes.json").read_bytes())
        assert not set(HASHES)&set(hashes)
        out=base/"out"
    else:
        assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
        for name in (SPEC,"src/statistics/triple_rank_substitutions.py","tools/run_triple_rank_substitutions.py","tools/profile_cell_runner.py"):
            assert (ROOT/name).read_bytes()==subprocess.check_output(["git","show",freeze+":"+name])
        sources=[ROOT/p for p in SOURCES]
        hashes=HASHES
        out=ROOT/"results/E2265"
    out.mkdir(parents=True,exist_ok=True)
    audit=phase=="auditor"
    allowed=set()
    install_guard(SPEC,out,allowed,set())
    write(out/(phase+"_started.json"),dict(freeze=freeze))
    objects=[]
    with (out/(phase+"_inputs.jsonl")).open("xb") as log:
        for i,(p,h) in enumerate(zip(sources,hashes,strict=True)):
            log.write(encode([p.relative_to(ROOT).as_posix(),h])+b"\n")
            log.flush()
            allowed.add(p)
            try:
                raw=p.read_bytes()
            finally:
                allowed.remove(p)
            if i==0:
                raw=gzip.decompress(raw)
            assert hashlib.sha256(raw).hexdigest()==h
            if i==1:
                raw=gzip.decompress(raw)
            objects.append(json.loads(raw))
    pages,dispositions,metadata=study.project(*objects,owned=bool(owned))
    del objects
    write(out/(phase+"_roster.json"),dict(dispositions=dispositions,rows=metadata))
    summaries={}
    for panel,mode in (("ALL","WIDTH"),("ALL","ENDS"),("EVA_IDENTICAL_LINES","WIDTH")):
        group_pages=defaultdict(list)
        for (group,page),rows in sorted(pages.items()):
            if panel=="EVA_IDENTICAL_LINES":
                rows=[row for row in rows if all(z==i for z,i,f in row)]
            if rows:
                group_pages[group].append((page,rows))
        groups={}
        for group,items in sorted(group_pages.items()):
            values=[study.page(rows,panel+"/"+page,mode,audit) for page,rows in items]
            g=group_sum(values)
            groups[group]=g
            filename=f"{phase}_{panel}_{mode}_{group}.json.gz"
            payload=encode(g)
            with (out/filename).open("xb") as f:
                f.write(gzip.compress(payload,mtime=0,compresslevel=4))
            if audit:
                peer=out/filename.replace("auditor_","producer_",1)
                assert payload==gzip.decompress(peer.read_bytes())
            if time.monotonic()-start>600:
                raise TimeoutError("phase cap")
        key=panel+"_"+mode
        summaries[key]=study.assess(list(groups.values())) if groups else dict(status="INSUFFICIENT_SUPPORT")
    write(out/(phase+"_summary.json"),summaries)
    if audit:
        for suffix in ("summary.json","roster.json"):
            assert (out/("producer_"+suffix)).read_bytes()==(out/("auditor_"+suffix)).read_bytes()
    write(out/(phase+"_receipt.json"),dict(freeze=freeze,status="PASS",source_hashes=list(hashes),
        summary_sha256=hashlib.sha256(encode(summaries)).hexdigest(),seconds=round(time.monotonic()-start,3)))
    print(phase,{k:v["status"] for k,v in summaries.items()},dispositions)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=("producer","auditor"))
    p.add_argument("--freeze",default="invented")
    p.add_argument("--owned",choices=("stable","discordant"))
    a=p.parse_args()
    run(a.phase,a.freeze,a.owned)
