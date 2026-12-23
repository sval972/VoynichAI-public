"""Freeze the qualified donor-ceiling study without actual archive I/O."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2207 as run
q=run.OUT+"/owned/1795079065930409900/qualification.json"
proof=run.base.load(run.OUT+"/owned/1795079065930409900/independent_verification.json")
assert run.base.load(q)["status"]==proof["status"]=="PASS"
paths=set(run.base.load("data/metadata/E2202_registration.json")["bindings"])
paths.update((run.CODE,run.PROTOCOL,"tools/E2207_register.py","tools/E2207_qualify.py","tools/E2207_verify.py",
    "tools/E2206_independent.py","src/statistics/page_edit_support.py",
    "experiments/20261119_PAGE_EDIT_CEILING_DECISION.md","reports/E2207_READINESS_REPORT.md",
    "data/metadata/20261119_PAGE_EDIT_CEILING_source_history.json","data/metadata/E2202_closure.json"))
paths.update(p.relative_to(ROOT).as_posix() for p in (ROOT/run.OUT).rglob("*") if p.is_file())
assert not set(run.SOURCE)&paths
assert not any(p.startswith(("data/raw/","data/transcriptions/","data/images/")) or
    p.endswith(".gz") and "/owned/" not in p for p in paths)
run.base.write(run.REG,dict(status="FROZEN_READY",id="E2207",source=run.SOURCE,
    bindings={p:run.base.sha(p) for p in sorted(paths)},qualification=q,
    role="DERIVED_E2202_ALL_TRAIN_FRAMES",native_passes=dict(producer=1,auditor=1),
    source_payload_reads_at_registration=0,protected_passes=0,raw_image_external_passes=0,
    whole_old_JSON_decoded=True,qualified_per_word_scores_declared_input_and_recomputed=True,
    exact_old_scopes_preserved_closed=True,history="data/metadata/20261119_PAGE_EDIT_CEILING_source_history.json",
    manual_history="E2202 closure/report/original source-free failure and honest carryover; E2201/E2200/E2199/E008 ancestry",
    donor_stock="All other retained same-page occurrences including future",typed_codepoints_only=True,
    first_characters_and_N_supplied=True,MS_first_words_omitted=True,preparation_blocks=1,
    bounds=dict(seconds_per_phase=300,working_set_bytes=768*1024**2,main_bytes=8*1024**2,tables_bytes=4*1024**2,package_bytes=128*1024**2),
    native_technical_recovery="At most one separately frozen purely technical correction per failed phase, no scientific changes"))
print("Registered E2207 without actual-source admission",len(paths),"bindings")
