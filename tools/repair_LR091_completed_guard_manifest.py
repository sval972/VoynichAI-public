"""Explicit additive metadata correction; no research source/result changes."""
from pathlib import Path
from datetime import datetime,timezone
import sys,shutil
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=Path('results/LR091/report_artifact_manifest.json');original=load(p);bad=[s for s,h in original['hashes'].items() if sha(s)!=h];expected='logs/storage_resume_2026_10_03/LR091_PRIMARY_REVIEW_RETENTION_V2.log';assert bad==[expected]
check_guard('LR091_PRIMARY_REVIEW_RETENTION_V2');verify_bindings(original['frozen_input_hash_checks'])
archive=p.with_name('report_artifact_manifest_v1_pre_guard_completion.json');assert not archive.exists();shutil.copyfile(p,archive)
report=Path('reports/LR091_RECENT_PRIMARY_EVIDENCE_REPORT.md');report_archive=report.with_name('LR091_RECENT_PRIMARY_EVIDENCE_REPORT_v1.md');assert not report_archive.exists();shutil.copyfile(report,report_archive)
report.write_text(report.read_text(encoding='utf8')+'\nFinal integrity amendment: sealing inside the active retention worker preceded its final log line. A fresh post-completion check found only that log hash changed. The original manifest and report are preserved; the canonical manifest is explicitly revised after the worker/guard finished, including the final guard receipt. Scientific sources, read scope, exposure, conclusions and unexecuted draft remain unchanged.\n',encoding='utf8')
correction=Path('results/LR091/guard_seal_timing_correction.json');assert not correction.exists();dump(correction,dict(utc=datetime.now(timezone.utc).isoformat(),reason='Active worker printed its seal path count after seal hashed its log',changed_path=expected,original_expected_hash=original['hashes'][expected],completed_log_hash=sha(expected),original_manifest_preserved=archive.as_posix(),original_manifest_sha256=sha(archive),original_report_preserved=report_archive.as_posix(),scientific_sources_and_results_unchanged=True,original_manifest_not_full_pass_after_worker_log_close=True,canonical_manifest_revised_explicitly=True))
paths=sorted(set(original['tracked_artifact_paths']+[archive.as_posix(),report_archive.as_posix(),correction.as_posix(),'tools/repair_LR091_completed_guard_manifest.py','logs/storage_resume_2026_10_03/LR091_PRIMARY_REVIEW_RETENTION_V2_guard.json']))
revised=dict(original);revised.update(version=2,created_utc=datetime.now(timezone.utc).isoformat(),supersedes_manifest=archive.as_posix(),supersedes_manifest_sha256=sha(archive),correction=correction.as_posix(),all_workers_and_guard_logs_closed_before_seal=True,hashes={s:sha(s) for s in paths},tracked_artifact_paths=paths)
dump(p,revised);verify_bindings(revised['hashes']);verify_bindings(revised['frozen_input_hash_checks']);print(dict(status='PASS_POST_COMPLETION_HASHES',paths=len(paths),original_manifest_and_report_preserved=True,scientific_changes=False))
