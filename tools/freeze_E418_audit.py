from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import registration_commit
R=Path('results/E418/v1');assert (R/'summary.json').is_file() and not (R/'incomplete.json').exists() and load(R/'summary.json')['epochs']==80;paths=['tools/verify_E418_resolution_learning.py','data/metadata/E418_preregistration.json']+[p.as_posix() for p in R.rglob('*') if p.is_file()];p=Path('data/metadata/E418_audit_freeze_v1.json');assert not p.exists();dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={v:sha(v) for v in paths},auditor_code_prepared_and_frozen_before_new_endpoint=True,old_E405_failure_known_before_auditor_derivation=True,producer_progress_seen=True,audit_limits=dict(CTC_per_target_absolute_difference=1e-6,GPU_same_hardware_logit_difference=0,maximum_seconds=600),full_gradient_trajectory_replay_not_claimed=True));registration_commit('E418_AUDIT_V1',paths+[p.as_posix(),'tools/freeze_E418_audit.py'],'Freeze fixed higher-resolution learning outputs for prewritten draw checkpoint emission and metric audit');print('E418 audit frozen')
