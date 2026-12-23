"""Register the qualified stopped-word study with zero actual input reads."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2212 as run

owned = run.OUT+"/owned/1795093999039453900"
qualification = owned+"/qualification.json"
proof = run.load(owned+"/independent_verification.json")
assert run.load(qualification)["status"] == proof["status"] == "PASS"
snapshot = run.load(run.OUT+"/preparation/full_rehearsal_bindings.json")
assert all(run.files.digest(ROOT/path) == value for path, value in snapshot["bindings"].items())
paths = {
    run.CODE, run.PROTOCOL, "tools/E2212_register.py", "tools/E2212_qualify.py",
    "tools/E2212_verify.py", "tools/E2212_readback_qualify.py",
    "src/statistics/stopped_extent_words.py", "tools/qualify_stopped_extent_words.py",
    "tools/E2211.py", "tools/E2211_qualify.py", "tools/E2211_verify.py",
    "src/statistics/two_scale_reuse.py", "tools/E2194_span.py",
    "tools/E2206_independent.py", "tools/prepare_unit_edit_reference.py",
    "experiments/20261119_STOPPED_WORD_EXTENT_DECISION.md",
    "reports/20261119_STOPPED_WORD_EXTENT_MATH_READINESS.md",
    "reports/E2212_READINESS_REPORT.md",
    "data/metadata/20261119_STOPPED_WORD_EXTENT_source_history.json",
    "data/metadata/folio_split.json", "data/metadata/E005_development_folds.json",
    "data/metadata/E2211_closure.json",
}
for folder in (ROOT/run.OUT, ROOT/"results/preparation/20261119_stopped_extent_math"):
    paths.update(path.relative_to(ROOT).as_posix() for path in folder.rglob("*") if path.is_file())
assert not set(run.SOURCE) & paths
assert not any(path.startswith(("data/raw/", "data/transcriptions/", "data/images/"))
               or path.endswith(".gz") and "/owned/" not in path and "/preparation/" not in path
               for path in paths)
run.write(run.REG, dict(
    id="E2212", status="FROZEN_READY", source=run.SOURCE,
    role="DERIVED_E2211_ALL_TRAIN_FRAMES",
    literal_input_container_role="DERIVED_E2210_ALL_TRAIN_FRAMES",
    frame_guard_adapter="Check literal role before copied-header ancestral schema validation, preserving original role/archive/frames",
    bindings={path: run.files.digest(ROOT/path) for path in sorted(paths)},
    qualification=qualification, preparation_blocks=2,
    native_passes=dict(producer=1, auditor=1),
    actual_corpus_payload_reads_at_registration=0, protected_passes=0,
    raw_images_external_passes=0, original_scopes_preserved_closed=True,
    previous_numeric_results_declared_reused_but_excluded_from_features=True,
    source_history="data/metadata/20261119_STOPPED_WORD_EXTENT_source_history.json",
    manual_history="E2211 closure/receipts and E2210/E2208/E2207/E2202/E2200/E2199/E008 ancestry",
    N_and_layout_supplied=True, original_MS_first_words_omitted=True,
    first_heads_widths_word_counts_predicted=True,
    original_source_frames_preserved=True, model_record_final_EOS_explicit=True,
    word_frozen_page_rows=True, complete_width_and_spelling_decomposition=True,
    actual_full_invented_outcome=proof["outcome"],
    all_decision_support_paths_separately_qualified=True,
    bounds=dict(seconds_per_phase=900, working_set_bytes=768*1024**2, max_extent=512,
                main_bytes=12*1024**2, tables_bytes=8*1024**2,
                generation_sidecar_bytes=8*1024**2, package_bytes=256*1024**2),
    numerical_tolerance=1e-8, statistical_packing_guard=1e-9,
    native_technical_recovery="At most one separately frozen pure technical correction per failed phase with no scientific changes",
    runtime=dict(python=sys.version, numpy=np.__version__),
))
print("Registered E2212 with", len(paths), "bindings and zero actual corpus admissions")
