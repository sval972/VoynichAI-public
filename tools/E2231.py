"""Frozen exact page-inventory accounting of completed TRAIN cohorts."""
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2228 as reference
from tools import page_bag_study as study

files,write,load,compare,read_archive = reference.files,reference.write,reference.load,reference.compare,reference.read_archive
SOURCE = {"results/E2230/producer.json.gz":"a76fca1e69c987348516f0c0b14790ffd6fa4aea0a8979f12eac465034cb5f5c"}
OWNED_SOURCE = {"results/E2230/owned/1795212187813882100/producer.json.gz":
                "58c3eba8bf50cf95565acd2eb4f818722dba5199e36315e6d21ce238435d82e7"}
OUT,REG = "results/E2231","data/metadata/E2231_registration.json"
CODE,PROTOCOL = "tools/E2231.py","experiments/E2231_PAGE_INVENTORY_PROTOCOL.md"
HARD_SECONDS,MAIN_BYTES,PACKAGE_BYTES = 1200,32*1024**2,128*1024**2


def layout(owned=False):
    if owned:
        value = load(reference.OWNED_LAYOUT)
        return value["split"],value["folds"]
    return load("data/metadata/folio_split.json"),load("data/metadata/E005_development_folds.json")["folds"]


def run_once(sources,out,audit,freeze,owned=False):
    phase = "auditor" if audit else "producer"
    assert sources == (OWNED_SOURCE if owned else SOURCE)
    assert len(sources) == 1
    assert not (ROOT/out/(phase+"_started.json")).exists()
    started,peak,consumed,outputs = time.monotonic(),0,[],{}
    packet = None
    write(out+"/"+phase+"_started.json",dict(freeze_commit=freeze,owned=owned,
        role="E2230_COMPLETED_TRAIN_PAGE_INVENTORY_ACCOUNTING"))
    def budget():
        nonlocal peak
        peak = max(peak,files.working_set())
        assert peak < 384*1024**2 and time.monotonic()-started < HARD_SECONDS
    try:
        with (ROOT/out/(phase+"_source_journal.jsonl")).open("xb") as journal, (
                ROOT/out/(phase+"_progress.jsonl")).open("xb") as progress:
            def checkpoint(row):
                progress.write(files.encode(row))
                progress.flush()
                assert progress.tell() < 2*1024**2
                budget()
            def read(path):
                assert path in sources and path not in consumed and (ROOT/path).resolve().is_relative_to(ROOT)
                consumed.append(path)
                role = "OWNED_INVENTED" if owned else "DERIVED_E2230_TRAIN_OUTPUT"
                journal.write(files.encode(dict(path=path,sha256=sources[path],role=role,status="ATTEMPTED")))
                journal.flush()
                result = read_archive(path,sources[path],64*1024**2)
                budget()
                return result
            def seal(value):
                nonlocal packet
                assert packet is None
                packet = value
                assert len(files.encode(packet)) < MAIN_BYTES
                path = out+"/"+phase+"_projection.json.gz"
                write(path,packet,True)
                outputs[path] = files.digest(ROOT/path)
                if audit:
                    receipt = load(out+"/producer_projection_seal.json")
                    old = out+"/producer_projection.json.gz"
                    assert receipt["freeze_commit"] == freeze and receipt["sources"] == sources
                    assert receipt["sha256"] == files.digest(ROOT/old)
                    compare(read_archive(old,receipt["sha256"],MAIN_BYTES),packet)
                write(out+"/"+phase+"_projection_seal.json",dict(
                    freeze_commit=freeze,sources=sources,path=path,sha256=outputs[path],new_fit_parameters=0))
                checkpoint(dict(stage="PROJECTION_SEALED_BEFORE_INVENTORY_ANALYSIS"))
            split,folds = layout(owned)
            result = study.evaluate(sources,split,folds,audit,owned,read,files.encode,checkpoint,seal,budget)
        assert set(consumed) == set(sources) and len(consumed) == len(sources) and packet is not None
        assert len(files.encode(result)) < MAIN_BYTES
        path = out+("/auditor_candidate.json.gz" if audit else "/producer.json.gz")
        write(path,result,True)
        outputs[path] = files.digest(ROOT/path)
        receipt = dict(status="CANDIDATE_UNVERIFIED" if audit else "COMPLETE",
            freeze_commit=freeze,outcome=result["outcome"],sources_consumed=consumed,
            outputs=outputs,seconds=time.monotonic()-started,peak_working_set_bytes=peak,
            original_source_file_admissions=len(consumed),owned=owned,
            actual_source_file_admissions=0 if owned else len(consumed))
        if audit:
            write(out+"/auditor_candidate.json",receipt)
            p = load(out+"/producer_complete.json")
            assert p["status"] == "COMPLETE" and p["freeze_commit"] == freeze
            assert p["sources_consumed"] == consumed
            assert all(files.digest(ROOT/key) == value for key,value in p["outputs"].items())
            old = out+"/producer.json.gz"
            maximum = compare(read_archive(old,p["outputs"][old],MAIN_BYTES),result)
            receipt.update(status="AUDIT_PASS",maximum_audit_delta=maximum)
        assert sum(path.stat().st_size for path in (ROOT/out).rglob("*") if path.is_file()) < PACKAGE_BYTES
        budget()
        receipt.update(seconds=time.monotonic()-started,peak_working_set_bytes=peak)
        write(out+"/"+phase+"_complete.json",receipt)
        return receipt
    except BaseException as error:
        import traceback
        write(out+"/"+phase+"_original_failure.json",dict(error_type=type(error).__name__,
            error=str(error),traceback=traceback.format_exc(),sources_attempted=consumed,
            seconds=time.monotonic()-started,peak_working_set_bytes=peak))
        raise


def main():
    freeze = sys.argv[sys.argv.index("--freeze-commit")+1]
    reg = load(REG)
    assert reg["sources"] == SOURCE and not set(SOURCE)&set(reg["bindings"])
    assert all(files.digest(ROOT/path) == value for path,value in reg["bindings"].items())
    assert load(reg["qualification"])["status"] == "PASS"
    assert subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip() == freeze
    for path in (REG,CODE,PROTOCOL):
        assert sha256(subprocess.check_output(["git","show",freeze+":"+path],cwd=ROOT)).hexdigest() == files.digest(ROOT/path)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS")
        return
    audit = "--audit" in sys.argv
    assert not any((ROOT/OUT/(phase+"_original_failure.json")).exists() for phase in ("producer","auditor"))
    if audit:
        receipt = load(OUT+"/producer_complete.json")
        assert receipt["status"] == "COMPLETE" and receipt["freeze_commit"] == freeze
        assert all(files.digest(ROOT/path) == value for path,value in receipt["outputs"].items())
    print(json.dumps(run_once(SOURCE,OUT,audit,freeze)))


if __name__ == "__main__":
    main()
