from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
p=load('data/metadata/E425_preregistration.json');verify_bindings(p['bindings']);fix=load('data/metadata/E425_audit_boundary_v2_freeze.json');verify_bindings(fix['bindings']);a=load('results/E425/v1/independent_audit.json');assert a['status']=='pass';check_guard('E425_OFFLINE_INSTALL');check_guard('E425_INSTALL_AUDIT_V2');g=load('logs/storage_resume_2026_10_03/E425_INSTALL_AUDIT_guard.json');assert g['worker_returncode']==1 and not g['storage_events'] and not g['stop_reason']
report='reports/E425_HASH_BOUND_OFFLINE_READER_INSTALL_REPORT.md';Path(report).write_text('''# E425 — Exact offline overlay installation verified; runtime/model qualification next

G1 PASS, G2 PASS_METADATA_RECORD_PIP_CHECK, G3 PASS_INHERITED_METADATA, G4 PASS. All58frozen wheels acquired/digests/name/version exact,137,786,698raw bytes. Offline/no-deps/no-index/ignore-installed installation into the private overlay retained logs and install report. Pip check finds no broken requirements. Independent audit verifies8,260hashed installed RECORD entries/408,598,660bytes, each within privateenv; inherited original package versions/declarations unchanged. Metadata/RECORD snapshots and declared hash ledger preserved. No fresh entire inherited runtime content rehash claim.

Original auditor failed on a project-bytecode path outside venv, despite the preregistered PYTHONPYCACHEPREFIX. Original code/log/refusal preserved unchanged. Separately frozen corrected auditor allows only5,374generated unhashed .pyc records under exact cache/pycache_E425; every hashed package record still requires private-env boundary and exact SHA256/length. No package files changed to rescue the audit. Corrected audit43.9999seconds/physical guards clean; original guard's return1 is an assertion, no physical disk fault.

Producer101.18seconds/guard107.33seconds, sampled projectfiles699,420,505bytes under2GiB planning budget. Sample covers registered raw/results/env/cache/temp subset, not continuous whole-disk/RAM measurement. All received wheels/raw source versions preserved; existing environments never install targets. Pip/build tooling executed in prior/current phases, but reader/CoreML imports, model loading, forwards, GPU calls and new corpus/graphic exposure remain absent. Isolated overlay explicitly shares read-only Torch/base prerequisites and local copies take priority; it is not an independent fresh Torch environment.

Next separately register source-free import/model-loading/preprocessing/numerical/decoder qualification. Only after readiness can a fixed known-TRAIN canary run. Acquired pretrained model may overlap that training material; a canary cannot establish fresh generalization. No native key/language/sounds/meaning or decipherment. No Azure resource required.

## Plain-language explanation

**Question.** Can we install the exact reader software without changing earlier experiments' setup?

**Approach.** We downloaded fingerprinted packages, installed them offline into a separate overlay, and checked installed files and dependencies.

**Findings.** Installation and file checks passed. An audit assumption about where generated cache files live was corrected transparently; the first failed audit remains preserved.

**Limitations.** Installed software has not yet been shown to load the model or read a line. Some prerequisites are shared read-only.

**Next step.** Qualify the model loader and synthetic calculations before testing the existing known training images.
''',encoding='utf8')
dump(Path('results/E425/retention_validation.json'),dict(status='pass',predictions=a['predictions'],raw_wheels=58,raw_bytes=137786698,installed_hashed_record_entries=8260,installed_hashed_bytes=408598660,generated_project_cache_records=5374,original_boundary_audit_failure_preserved=True,no_model_runtime_or_reading_claim=True))
bindings=dict(p['bindings']);bindings.update(fix['bindings']);extras=[r['path'] for r in load('results/E425/v1/raw_wheel_manifest.json')];note='E425 exactofflineinstall:G1–G4PASS/58wheels137786698bytes/8260hashedRECORDentries408598660bytes, dependencies/oldmetadata exact. Original bytecodeboundary assertion retained, separately frozen narrowcache correction5374pyc/clean guards. ~699MBsampled/101.18sbody; reader/model/inference untested, next sourcefree qualification.'
print(dict(sealed=seal('E425',report,note,extras,'Hash-bound wheel acquisition/offline overlay installation and record audit; no model runtime/recognition certification',bindings)))
