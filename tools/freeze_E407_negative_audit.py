from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
from tools.research_checkpoint_helpers import registration_commit
paths=['tools/verify_E407_incomplete_negative.py','data/metadata/E407_preregistration.json','logs/storage_resume_2026_10_03/E407_known_block_producer_v1.log','logs/storage_resume_2026_10_03/E407_known_block_producer_v1_guard.json','tools/E407_registered_cap_supervisor.py','tools/stop_E407_registered_cap_v2.ps1','logs/E407_external_cap_enforcement_plan.md','logs/E407_external_supervisor_path_separator_refusal.md']+[p.as_posix() for p in Path('results/E407/v1').rglob('*') if p.is_file()];p=Path('data/metadata/E407_negative_audit_freeze_v1.json');assert not p.exists();dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={v:sha(v) for v in paths},partial_source_and_stop_results_seen_before_auditor_design=True,no_completed_long_case_claim=True));registration_commit('E407_NEGATIVE_AUDIT_V1',paths+[p.as_posix(),'tools/freeze_E407_negative_audit.py'],'Freeze audit of incomplete long-case search and recorded operational cap overrun');print('E407 negative audit frozen')
