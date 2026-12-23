"""Register the qualified unit-edit comparison without actual-source admission."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2210 as run

qualification = run.OUT + "/owned/1795086982970376300/qualification.json"
proof = run.base.load(run.OUT + "/owned/1795086982970376300/independent_verification.json")
assert run.base.load(qualification)["status"] == proof["status"] == "PASS"
paths = set(run.base.load("data/metadata/E2208_registration.json")["bindings"])
paths.update((
    run.CODE, run.PROTOCOL, run.PALETTE,
    "tools/E2210_register.py", "tools/E2210_qualify.py", "tools/E2210_verify.py",
    "src/statistics/unit_edit_support.py", "tools/qualify_unit_edit_support.py",
    "tools/prepare_unit_edit_reference.py",
    "experiments/20261119_UNIT_EDIT_CEILING_DECISION.md",
    "experiments/20261119_UNIT_EDIT_REFERENCE_PREPARATION.md",
    "reports/20261119_UNIT_EDIT_CEILING_MATH_READINESS.md",
    "reports/E2210_READINESS_REPORT.md",
    "data/metadata/20261119_UNIT_EDIT_NATIVE_history.json",
    "data/metadata/20261119_UNIT_EDIT_PALETTE_history.json",
    "data/metadata/20261119_UNIT_EDIT_REFERENCE_registration.json",
    "data/metadata/E2208_closure.json",
))
for folder in (
    ROOT / run.OUT,
    ROOT / "results/preparation/20261119_unit_edit_reference",
    ROOT / "results/preparation/20261119_unit_edit_support",
):
    paths.update(p.relative_to(ROOT).as_posix() for p in folder.rglob("*") if p.is_file())
assert not set(run.SOURCE) & paths
assert not any(
    p.startswith(("data/raw/", "data/transcriptions/", "data/images/"))
    or p.endswith(".gz") and "/owned/" not in p
    or p == "results/E008/v1/mapping_inventory.json"
    for p in paths
)
run.base.write(run.REG, dict(
    status="FROZEN_READY", id="E2210", source=run.SOURCE,
    bindings={p: run.base.sha(p) for p in sorted(paths)},
    qualification=qualification, role="DERIVED_E2208_ALL_TRAIN_FRAMES",
    native_passes=dict(producer=1, auditor=1),
    source_payload_reads_at_registration=0, protected_passes=0,
    raw_image_external_passes=0,
    original_numerical_forecasts_declared_input_and_preserved=True,
    independent_scalar_readback_required=True,
    exact_old_scopes_preserved_closed=True,
    history="data/metadata/20261119_UNIT_EDIT_NATIVE_history.json",
    palette_history="data/metadata/20261119_UNIT_EDIT_PALETTE_history.json",
    manual_history="E008/E105/E106/E1569/E1570-rule/E2067/E2089 and E2208 closure plus ancestry",
    palette_sha256=run.PALETTE_SHA, all_segmentations_allowed=True,
    donor_stock="Every other retained page occurrence plus off-three-fold fitting types",
    first_characters_and_N_supplied=True, MS_first_words_omitted=True,
    preparation_blocks=2, preparation_readback_failure_preserved=True,
    preparation_correction="Rename shadowed import in independent checker only",
    full_invented_outcome="UNASSESSABLE_UNIT_EDIT_CEILING",
    supported_inference_branches_separately_qualified=True,
    bounds=dict(seconds_per_phase=300, working_set_bytes=768*1024**2,
        main_bytes=8*1024**2, tables_bytes=4*1024**2, package_bytes=128*1024**2),
    native_technical_recovery="At most one separately frozen pure technical correction per failed phase with no scientific changes",
))
print("Registered E2210 without actual-source admission", len(paths), "bindings")
