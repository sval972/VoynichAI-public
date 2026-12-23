from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
from tools.research_checkpoint_helpers import registration_commit
paths=['tools/verify_E410_known_block_replay.py','tools/E410_forward_checks.py','tests/test_E410_forward_checks.py','data/metadata/E410_preregistration.json']+[p.as_posix() for p in Path('results/E410/v1').rglob('*') if p.is_file()];p=Path('data/metadata/E410_audit_freeze_v1.json');assert not p.exists();dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={v:sha(v) for v in paths},producer_progress_and_summary_seen_before_auditor_design=True,independent_forward_key_route_source_membership_checks_no_solver_calls=True,maximum_cooperative_seconds=1200,planned_storage_bytes=52428800,planned_RAM_bytes=2147483648,no_new_fit_or_source_decode=True));registration_commit('E410_AUDIT_V1',paths+[p.as_posix(),'tools/freeze_E410_audit.py'],'Freeze independent forward validation of every retained realistic key and root reference, with censor outcomes unchanged');print('E410 audit frozen')
