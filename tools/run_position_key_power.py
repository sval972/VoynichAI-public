"""Local one-pass joint manuscript and known-readable power calibration."""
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
from src.statistics import position_key_power as study
from tools.run_leaf_return_process import SOURCES,HASHES,write,encode,install_guard
from tools.run_annotated_substitution_surplus import SOURCES as HISTORICAL

SPEC="experiments/E2287_POSITION_KEY_POWER.md"
PATHS=(*SOURCES[:3],"data/metadata/E005_development_folds.json",HISTORICAL["Latin"][0])
DIGESTS=(*HASHES[:3],"a1dae35e7c85820d7b964ff8f682e4a269fcb52dc2ab833b34061bcfbb6ecf56",HISTORICAL["Latin"][1])


def run(phase,freeze,owned):
    start=time.monotonic()
    audit=phase=="auditor"
    if owned:
        base=ROOT/"results/preparation/20261123_key_power"/owned
        files=[base/n for n in ("ledger.gz","profile.gz","split.json","folds.json","historical.conllu")]
        hashes=json.loads((base/"hashes.json").read_bytes())
        assert not set(hashes)&set(DIGESTS)
        out=base/"out"
    else:
        assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
        for name in (SPEC,"tools/run_position_key_power.py","src/statistics/position_key_power.py",
                     "src/statistics/native_ending_agreement.py","src/statistics/ending_agreement.py",
                     "src/statistics/hidden_word_context.py","src/statistics/lemma_control.py",
                     "src/statistics/triple_rank_substitutions.py","tools/run_annotated_substitution_surplus.py",
                     "tools/run_leaf_return_process.py","tools/profile_cell_runner.py","tools/run_triple_rank_substitutions.py"):
            assert (ROOT/name).read_bytes()==subprocess.check_output(["git","show",freeze+":"+name])
        files=[ROOT/n for n in PATHS]
        hashes=DIGESTS
        out=ROOT/"results/E2287"
    out.mkdir(parents=True,exist_ok=True)
    allowed=set()
    install_guard(SPEC,out,allowed,set())
    write(out/(phase+"_started.json"),dict(freeze=freeze))
    args=[]
    with (out/(phase+"_admissions.jsonl")).open("xb") as journal:
        for i,(path,h) in enumerate(zip(files,hashes,strict=True)):
            journal.write(encode([path.relative_to(ROOT).as_posix(),h])+b"\n")
            journal.flush()
            allowed.add(path)
            try:raw=path.read_bytes()
            finally:allowed.remove(path)
            if i==0:raw=gzip.decompress(raw)
            assert hashlib.sha256(raw).hexdigest()==h
            if i==1:raw=gzip.decompress(raw)
            if i==4:
                stream,natural,provenance=study.historical(raw,owned)
            else:
                args.append(json.loads(raw))
            del raw
    def save(key,value):
        data=encode(value)
        with (out/(phase+"_"+key+".json.gz")).open("xb") as f:f.write(gzip.compress(data,mtime=0))
        if audit:assert data==gzip.decompress((out/("producer_"+key+".json.gz")).read_bytes())
        if time.monotonic()-start>1200:raise TimeoutError("20 minute checkpoint cap")
    layouts,native,folds,log=study.layouts(*args)
    del args
    save("geometry",dict(layouts=layouts,eligible=log,source=provenance))
    original,baseline=study.measure(natural,{g:g%5 for g in natural},2287000,audit)
    save("natural",original)
    del original,natural
    summaries={"baseline":baseline,"views":{}}
    for i,v in enumerate(study.native.VIEWS):
        seed=2287100+i*100
        original,actual=study.measure(native[v],folds,seed,audit)
        save(v+"_manuscript",original)
        layout=layouts[v]
        size=sum(n+1 for _,_,_,n in layout)
        results=[]
        for j,start_at in enumerate(study.locations(len(stream),size)):
            rows,end=study.place(stream,start_at,layout)
            assert end-start_at==size
            table,info=study.measure(rows,folds,seed+1+j,audit)
            comparison=study.paired(original,table,seed+30+j)
            save(v+"_"+str(j),table)
            results.append(dict(start=start_at,end=end,summary=info,comparison=comparison))
        conclusion=study.decision(baseline,actual,[r["summary"] for r in results])
        conclusion["direct_latin_advantages"]=sum(r["comparison"]["status"]=="LATIN_AHEAD" for r in results)
        summaries["views"][v]=dict(native=actual,samples=results,decision=conclusion)
    save("summary",summaries)
    digest=hashlib.sha256(encode(summaries)).hexdigest()
    write(out/(phase+"_receipt.json"),dict(sha256=digest,freeze=freeze,seconds=round(time.monotonic()-start,2)))
    print({k:v["decision"] for k,v in summaries["views"].items()})


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=("producer","auditor"))
    p.add_argument("--owned",choices=("detectable","no_edges"))
    p.add_argument("--freeze",default="invented")
    a=p.parse_args()
    run(a.phase,a.freeze,a.owned)
