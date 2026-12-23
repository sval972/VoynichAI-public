"""Registered native FSG TRAIN-only projection and dictionary certificates."""
from hashlib import sha256
from pathlib import Path
import argparse,gzip,json,sqlite3,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.statistics import fsg_dictionary as study,mixed_dictionary
from tools import run_indel_partners as resource
from tools.profile_cell_runner import install_guard,resolved

SPEC="data/metadata/E2261_registration.json"
OWN="results/preparation/20261123_fsg_dictionary"
SOURCE="results/E2249/producer_output.json.gz"
SHA="e1cff35d5cf73a9361e5d0681715ca8ece80a8c259bd916a76d2385ac37ed82b"
DATABASE="data/processed/corpus.sqlite3"
SPLIT="data/metadata/folio_split.json"


def encode(o):
    return json.dumps(o,sort_keys=True,separators=(",",":"),allow_nan=False).encode()


def write(p,o):
    with p.open("xb") as f:f.write(encode(o))


def run(phase,spec_path,freeze):
    start=time.monotonic();owned=spec_path!=SPEC
    if owned:
        assert spec_path in [f"{OWN}/{variant}/spec.json" for variant in ("same","distinct")] and freeze=="invented"
    else:assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
    spec_file=resolved(spec_path);raw=spec_file.read_bytes();s=json.loads(raw)
    if owned:
        prefix=spec_file.parent.relative_to(ROOT).as_posix()
        assert all(s[k]==prefix+"/"+name for k,name in (("db","test.sqlite3"),("source","source.json.gz"),("split","split.json"),("out","output")))
        assert s["source_sha"]!=SHA
    else:
        assert subprocess.check_output(["git","show",freeze+":"+spec_path])==raw
        assert (s["source"],s["source_sha"],s["db"],s["split"],s["out"])==(SOURCE,SHA,DATABASE,SPLIT,"results/E2261")
    study.occ.sat.solver_class()
    out=resolved(s["out"]);out.mkdir(parents=True,exist_ok=True)
    checking=set();admitted=set();install_guard(spec_path,out,admitted,checking)
    for p,h in s["bindings"].items():
        x=resolved(p);checking.add(x)
        try:assert sha256(x.read_bytes()).hexdigest()==h,p
        finally:checking.remove(x)
    prior=None;audit=phase=="auditor"
    assert not list(out.glob("*failure.json"))
    if audit:
        prior=json.loads((out/"producer_receipt.json").read_bytes());assert prior["freeze"]==freeze and prior["status"]=="PASS"
    write(out/(phase+"_started.json"),dict(phase=phase,freeze=freeze))
    seen=[];peak=0
    try:
        with (out/(phase+"_admissions.jsonl")).open("xb") as journal,(out/(phase+"_progress.jsonl")).open("xb") as log:
            def checkpoint(*row):
                nonlocal peak
                peak=max(peak,resource.parent.local.previous.working_set())
                assert peak<768*1024**2 and time.monotonic()-start<900
                log.write(encode(row)+b"\n");log.flush()
            def intake(p,h,role):
                assert p not in seen
                seen.append(p);journal.write(encode([p,h,role])+b"\n");journal.flush()
            def read(p,h,role):
                intake(p,h,role);x=resolved(p);admitted.add(x)
                try:body=x.read_bytes()
                finally:admitted.remove(x)
                assert sha256(body).hexdigest()==h
                return body
            split=json.loads(read(s["split"],s["split_sha"],"SPLIT"))
            packet=json.loads(gzip.decompress(read(s["source"],s["source_sha"],"EVA_DERIVED_TRAIN")))
            assert packet["role"]=="DERIVED_TRAIN_MIXED_DICTIONARIES"
            records=packet["records"]
            groups,paired=mixed_dictionary.unpack(records,split,packet["provenance"])
            assert [sum(sum(row[j].values()) for row in paired) for j in (1,2)]==[371,390]
            assert packet["scoped_split"]=={g:split[g] for g in groups}
            path=resolved(s["db"]);st=path.stat()
            intake(s["db"],study.SOURCE_SHA,"FG_TRAIN_PAGE_AND_GROUP_SQL_ONLY_SOURCE_ID_HASH")
            # URI flags and query-only mode apply independently of the filesystem guard.
            uri=path.as_uri()+"?mode=ro&immutable=1"
            db=sqlite3.connect(uri,uri=True)
            try:fg,ledger=study.project_database(db,split,audit,checkpoint)
            finally:db.close()
            assert (st.st_size,st.st_mtime_ns)==(path.stat().st_size,path.stat().st_mtime_ns)
            seal=sha256(encode(ledger)).hexdigest()
            with (out/(phase+"_projection.json.gz")).open("xb") as f:f.write(gzip.compress(encode(ledger),mtime=0))
            checkpoint("FG_ROLE_RECONCILED",len(ledger),len(fg),seal)
            result=study.analyze(fg,records,paired,audit,checkpoint)
            if owned:assert result["outcome"]==s["expected"]
            payload=gzip.compress(encode(dict(result=result,source_sha256=study.SOURCE_SHA,ledger_sha256=seal)),mtime=0)
            assert len(payload)<64*1024**2
            with (out/(phase+"_output.json.gz")).open("xb") as f:f.write(payload)
            digest=sha256(payload).hexdigest()
            if prior:
                assert prior["sha256"]==digest and prior["ledger_sha256"]==seal
            checkpoint("complete")
            receipt=dict(freeze=freeze,status="PASS",outcome=result["outcome"],ledger_sha256=seal,sha256=digest,
                         db_bytes=st.st_size,db_mtime_ns=st.st_mtime_ns,reads=seen,source_rows=len(ledger),eligible=len(fg),
                         protected_returned=0,seconds=time.monotonic()-start,peak=peak)
            write(out/(phase+"_receipt.json"),receipt);print(receipt,flush=True)
    except BaseException as exc:
        write(out/(phase+"_original_failure.json"),dict(error=repr(exc),exposures=seen))
        raise


if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("phase",choices=("producer","auditor"));ap.add_argument("--spec",required=True);ap.add_argument("--freeze",required=True)
    a=ap.parse_args();run(a.phase,a.spec,a.freeze)
