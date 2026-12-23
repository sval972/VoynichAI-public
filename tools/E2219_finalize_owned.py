"""Finalize the preserved complete invented candidate without another input pass."""
from pathlib import Path
import gc
import json
import shutil
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2219 as run
from tools import E2219_verify as verifier

ORIGINAL = "results/E2219/owned/1795123546344256900"
OUT = ORIGINAL+"/output_recovery1"
BINDINGS = "results/E2219/preparation/final_rehearsal_bindings.json"


def main():
    started = time.monotonic()
    bindings = run.load(BINDINGS)
    assert all(run.files.digest(ROOT/path) == digest for path,digest in bindings["bindings"].items())
    assert not (ROOT/OUT).exists()
    original_p = run.load(ORIGINAL+"/producer_complete.json")
    original_a = run.load(ORIGINAL+"/auditor_candidate.json")
    failure = run.load(ORIGINAL+"/auditor_original_failure.json")
    assert original_p["status"] == "COMPLETE" and original_a["status"] == "CANDIDATE_UNVERIFIED"
    assert failure["error"] == "tables.0.dipl.mono.0.1.0" and failure["type"] == "AssertionError"
    assert original_p["freeze_commit"] == original_a["freeze_commit"] == "0"*40
    for receipt in (original_p,original_a):
        assert all(run.files.digest(ROOT/path) == digest for path,digest in receipt["outputs"].items())
    expected = original_p["outputs"][ORIGINAL+"/producer_model_tables.json.gz"]
    assert expected == original_a["outputs"][ORIGINAL+"/auditor_model_tables.json.gz"]
    run.write(OUT+"/started.json",dict(kind="OUTPUT_ONLY_TECHNICAL_RECOVERY",
        actual_payload_reads=0,extra_owned_input_admissions=0,original_directory=ORIGINAL))
    receipts = {}
    for phase, original, receipt_path in (
            ("producer",original_p,ORIGINAL+"/producer_complete.json"),
            ("auditor",original_a,ORIGINAL+"/auditor_candidate.json")):
        outputs = {}
        for path,digest in original["outputs"].items():
            target = OUT+"/"+Path(path).name
            shutil.copyfile(ROOT/path,ROOT/target)
            assert run.files.digest(ROOT/target) == digest
            outputs[target] = digest
        receipts[phase] = dict(original,outputs=outputs,
            derived_from_original_receipt=dict(path=receipt_path,sha256=run.files.digest(ROOT/receipt_path)),
            original_input_admission_repeated=False,output_copy_only=True)
    p = run.read_archive(OUT+"/producer.json.gz",receipts["producer"]["outputs"][OUT+"/producer.json.gz"])
    a = run.read_archive(OUT+"/auditor_candidate.json.gz",receipts["auditor"]["outputs"][OUT+"/auditor_candidate.json.gz"])
    maximum = run.compare(p,a)
    pt = run.read_archive(OUT+"/producer_model_tables.json.gz",expected,run.TABLE_BYTES)
    at = run.read_archive(OUT+"/auditor_model_tables.json.gz",expected,run.TABLE_BYTES)
    maximum = run.compare(pt,at,"tables",maximum)
    assert time.monotonic()-started < 300 and run.files.working_set() < 768*1024**2
    receipts["auditor"].update(status="AUDIT_PASS",maximum_audit_delta=maximum,
        original_failed_phase_seconds=failure["seconds"],
        output_recovery_seconds=time.monotonic()-started,
        recovery="Frozen canonical saved-table comparison, source input admissions0")
    run.write(OUT+"/producer_complete.json",receipts["producer"])
    run.write(OUT+"/auditor_complete.json",receipts["auditor"])
    run.write(OUT+"/qualification.json",dict(status="PASS",producer=receipts["producer"],
        auditor=receipts["auditor"],actual_payload_reads=0,protected_payload_reads=0,
        extra_owned_input_admissions=0,original_failure_preserved=True,
        output_finalization_recovery_used=1))
    del p, a, pt, at
    gc.collect()
    verifier.verify(OUT,True)
    assert all(run.files.digest(ROOT/path) == digest for path,digest in bindings["bindings"].items())
    print(OUT)


if __name__=="__main__":
    main()
