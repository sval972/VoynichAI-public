"""Freeze qualified fitting-stock support without actual-source I/O."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2208 as run
q=run.OUT+"/owned/1795080137833650100/qualification.json"
proof=run.base.load(run.OUT+"/owned/1795080137833650100/independent_verification.json")
assert run.base.load(q)["status"]==proof["status"]=="PASS"
paths=set(run.base.load("data/metadata/E2207_registration.json")["bindings"])
paths.update((run.CODE,run.PROTOCOL,"tools/E2208_register.py","tools/E2208_qualify.py","tools/E2208_verify.py",
    "experiments/20261119_FITTING_STOCK_EDIT_DECISION.md","reports/E2208_READINESS_REPORT.md",
    "data/metadata/20261119_FITTING_STOCK_EDIT_source_history.json","data/metadata/E2207_closure.json"))
paths.update(p.relative_to(ROOT).as_posix() for p in (ROOT/run.OUT).rglob("*") if p.is_file())
assert not set(run.SOURCE)&paths
assert not any(p.startswith(("data/raw/","data/transcriptions/","data/images/")) or
    p.endswith(".gz") and "/owned/" not in p for p in paths)
run.base.write(run.REG,dict(status="FROZEN_READY",id="E2208",source=run.SOURCE,
    bindings={p:run.base.sha(p) for p in sorted(paths)},qualification=q,
    role="DERIVED_E2207_ALL_TRAIN_FRAMES",native_passes=dict(producer=1,auditor=1),
    source_payload_reads_at_registration=0,protected_passes=0,raw_image_external_passes=0,
    original_numerical_forecasts_declared_input_and_preserved=True,independent_scalar_readback_required=True,
    exact_old_scopes_preserved_closed=True,history="data/metadata/20261119_FITTING_STOCK_EDIT_source_history.json",
    manual_history="E2207 closure/report/receipts and E2202/E2201/E2200/E2199/E008 ancestry",
    donor_stock="All other retained page occurrences including future, plus off-three-fold fitting word types",
    typed_codepoints_only=True,first_characters_and_N_supplied=True,MS_first_words_omitted=True,preparation_blocks=1,
    full_invented_outcome="UNASSESSABLE_FITTING_STOCK_EDIT",supported_inference_branches_separately_qualified=True,
    bounds=dict(seconds_per_phase=300,working_set_bytes=768*1024**2,main_bytes=8*1024**2,tables_bytes=4*1024**2,package_bytes=128*1024**2),
    native_technical_recovery="At most one separately frozen pure technical correction per failed phase, no scientific changes"))
print("Registered E2208 without actual-source admission",len(paths),"bindings")
