"""Independent paired historical source admission and endpoint-code calibration."""
import argparse
from collections import Counter,defaultdict
import gzip,hashlib,io,json
from pathlib import Path
import subprocess,sys,time

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.statistics import expansion_endpoint_codes as study
from tools import E1265 as history
from tools.profile_cell_runner import resolved,install_guard
from tools.run_occurrence_ambiguity import save
from tools.prepare_unit_edit_reference import working_set

PREP="results/preparation/20261123_expansion_codes"
SPEC="data/metadata/E2256_registration.json"
SOURCES={"data/processed/E013/v1/aligned_records.jsonl.gz":"3d3d6105a13b3292b78e3bbbcc7cbc29cf49b2fe352dd9365ed57cad0a8f1d8d",
         "results/E013/v1/runs.jsonl.gz":"654a1961b45e8bf9e6caf771cde5350b5d2da0642bb71712d09841ffa382057f"}


def run(phase,path,freeze):
    start=time.monotonic();spec_bytes=resolved(path).read_bytes();spec=json.loads(spec_bytes)
    owned=spec["owned"]
    if owned:
        assert path in [PREP+"/"+t+"/spec.json" for t in ("literal","surrogate","crowded")] and freeze=="invented"
        base=path.rsplit("/",1)[0];names=[base+"/aligned.gz",base+"/runs.gz"]
        assert spec["out"]==base+"/output" and not set(SOURCES.values())&set(spec["sources"].values())
    else:
        assert path==SPEC and spec["sources"]==SOURCES and spec["out"]=="results/E2256"
        assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
        assert subprocess.check_output(["git","show",freeze+":"+path])==spec_bytes
        names=list(SOURCES)
    assert set(spec["sources"])==set(names) and not set(names)&set(spec["bindings"])
    out=resolved(spec["out"]);out.mkdir(exist_ok=True,parents=True)
    admitted=set();hashing=set();install_guard(path,out,admitted,hashing)
    for p,h in spec["bindings"].items():
        f=resolved(p);hashing.add(f)
        try:assert hashlib.sha256(f.read_bytes()).hexdigest()==h,p
        finally:hashing.remove(f)
    assert not list(out.glob("*failure.json"));prev=None
    if phase=="auditor":
        prev=json.loads((out/"producer_receipt.json").read_bytes());assert prev["freeze"]==freeze and prev["status"]=="PASS"
    save(out/(phase+"_started.json"),dict(freeze=freeze,owned=owned))
    peak=0;seen=[]
    try:
        with (out/(phase+"_admissions.jsonl")).open("x",encoding="utf8") as journ,(out/(phase+"_progress.jsonl")).open("x",encoding="utf8") as log:
            def budget():
                nonlocal peak
                peak=max(peak,working_set())
                assert peak<768*1024**2 and time.monotonic()-start<300
            def checkpoint(*info):
                log.write(json.dumps(info)+"\n");log.flush();budget()
            streams=[]
            for name in names:
                assert name not in seen;seen.append(name)
                h=spec["sources"][name]
                journ.write(json.dumps(dict(path=name,sha256=h,role="INVENTED" if owned else "PAIRED_HISTORICAL_E013"))+"\n");journ.flush()
                f=resolved(name);admitted.add(f)
                try:blob=f.read_bytes()
                finally:admitted.remove(f)
                assert hashlib.sha256(blob).hexdigest()==h
                raw=gzip.decompress(blob);assert len(raw)<192*1024**2;streams.append(io.BytesIO(raw))
                del blob,raw
            rows,lineage=history.paired_runs(*streams,phase=="auditor",budget,True)
            for stream in streams:stream.close()
            pages=defaultdict(Counter);folds={};identities=[]
            for row in rows:
                p=row["page"];assert folds.setdefault(p,row["fold"])==row["fold"]
                a,b=([("".join(x)) for x in row["forms"][form]] for form in history.FORMS)
                pages[p].update(study.observations(a,b,phase=="auditor"))
                identities.append([row["run"],p,row["line"],row["ids"],hashlib.sha256(json.dumps([a,b]).encode()).hexdigest()])
            assert len(folds)==123 and set(folds.values())==set(range(5))
            result=study.evaluate(pages,folds,checkpoint)
            if owned:assert result["outcome"]==spec["expected"]
            data=dict(role="OWNED_EXPANSION_CODES" if owned else "E013_HISTORICAL_EXPANSION_CODES",
                      result=result,identities=identities,lineage=lineage,pages={p:[[*k,n] for k,n in sorted(c.items())] for p,c in pages.items()})
            blob=gzip.compress(json.dumps(data,sort_keys=True,separators=(",",":")).encode(),mtime=0)
            assert len(blob)<32*1024**2;digest=hashlib.sha256(blob).hexdigest()
            with (out/(phase+"_output.json.gz")).open("xb") as f:f.write(blob)
            if prev:assert prev["sha256"]==digest
            checkpoint("COMPLETE")
            rec=dict(status="PASS",freeze=freeze,owned=owned,sha256=digest,outcome=result["outcome"],
                     recognition=result["held_surrogate_over_literal"],seconds=time.monotonic()-start,peak_bytes=peak,exposures=seen)
            save(out/(phase+"_receipt.json"),rec);print(json.dumps(rec),flush=True)
    except BaseException as exc:
        save(out/(phase+"_original_failure.json"),dict(error=repr(exc),exposures=seen))
        raise


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("phase",choices=("producer","auditor"));p.add_argument("--spec",required=True);p.add_argument("--freeze",required=True)
    a=p.parse_args();run(a.phase,a.spec,a.freeze)
