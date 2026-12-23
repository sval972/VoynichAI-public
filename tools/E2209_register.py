"""Freeze the compact readable class calibration after complete owned readback."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2209 as run
folder=run.OUT+"/owned/1795082664994797700"
qualification=folder+"/qualification.json"
assert run.base.load(qualification)["status"]=="PASS"
proof=run.base.load(folder+"/independent_verification.json")
assert proof["status"]=="PASS" and proof["independent_source_word_pairs"]==46176
assert run.MAIN_BYTES==run.finalizer.MAX_OUTPUT==16*1024**2
paths=set(run.base.load("data/metadata/E2198_registration.json")["bindings"])
paths.update(run.base.load("data/metadata/E2208_registration.json")["bindings"])
paths.update((run.CODE,run.PROTOCOL,"tools/E2209_register.py","tools/E2209_qualify.py",
    "tools/E2209_cache_qualify.py","tools/E2209_verify.py","tools/qualify_readable_edit_ceiling.py",
    "src/statistics/page_edit_support.py","src/statistics/readable_edit_ceiling.py",
    "tools/E2203_local.py","tools/E2206_independent.py","data/metadata/E2198_closure.json",
    "data/metadata/E2203_preparation_closure.json","data/metadata/E2208_closure.json",
    "data/metadata/20261119_READABLE_EDIT_CEILING_source_history.json",
    "experiments/20261119_READABLE_EDIT_CEILING_DECISION.md","reports/E2209_READINESS_REPORT.md",
    "reports/20261119_READABLE_EDIT_CEILING_MATH_READINESS.md",
    "reports/RESEARCH_REVIEW_20261119_WORD_DONOR_CEILINGS.md",
    "results/E2203/preparation/local_qualification.json","results/E2203/preparation/sensitivity_qualification.json"))
paths.update(p.relative_to(ROOT).as_posix() for folder_name in (run.OUT,"results/preparation/20261119_readable_edit_ceiling")
    for p in (ROOT/folder_name).rglob("*") if p.is_file())
assert not set(run.SOURCE)&paths
assert not any(p.startswith(("data/raw/","data/transcriptions/","data/images/")) or
    p.endswith(".gz") and "/owned/" not in p for p in paths)
run.base.write(run.REG,dict(status="FROZEN_READY",id="E2209",source=run.SOURCE,
    bindings={p:run.base.sha(p) for p in sorted(paths)},qualification=qualification,
    source_role="DERIVED_E2198_HISTORICAL_PAIRED_FRAMES",passes=dict(producer=1,auditor=1),
    source_payload_reads_at_registration=0,protected_passes=0,raw_image_external_passes=0,
    historical_pairs=46176,historical_runs=7985,actual_events=123,invented_events=87,
    common_paired_edit_isolated_cohort=True,cells=list(run.CELLS),parameter_rates="Two fixed native SPAN panels,5components once per page each",
    source_first_words_omitted=True,first_characters_and_N_supplied=True,typed_Unicode_preserved=True,
    prior_scores_and_generation_decoded_unused=True,old_exact_scopes_preserved_closed=True,
    E2203_pipeline_endpoints_and_registration_parked=True,preparation_blocks=2,
    first_full_rehearsal_memory_failure_preserved=True,bounded_full_rehearsal_cache_correction_used=True,
    prelaunch_wrapper_cap_guard_fix_preserved=True,full_invented_support_unassessable=True,
    nonzero_four_cell_and_cumulative_remainders_separately_qualified=True,
    history="data/metadata/20261119_READABLE_EDIT_CEILING_source_history.json",
    manual_history="E2198 closure/report/receipts, E013 census/identity/exclusions, E2203 actual admissions0 and both failures",
    bounds=dict(seconds_per_phase=900,working_set_bytes=768*1024**2,main_bytes=run.MAIN_BYTES,tables_bytes=4*1024**2,
        package_bytes=128*1024**2,maximum_planned_main_bytes=15776768),
    native_technical_recovery="At most one separately frozen purely technical correction per failed phase under original science and bounds"))
print("Registered E2209 without actual-source admission",len(paths),"bindings")
