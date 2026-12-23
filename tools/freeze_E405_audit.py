from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import registration_commit
R=Path('results/E405/v1');assert (R/'summary.json').is_file() and not (R/'incomplete.json').exists();paths=['tools/verify_E405_controlled_learning.py','data/metadata/E405_preregistration.json']+[p.as_posix() for p in R.rglob('*') if p.is_file()];p=Path('data/metadata/E405_audit_freeze_v1.json');assert not p.exists()
dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={v:sha(v) for v in paths},producer_progress_seen_before_auditor_design=True,producer_endpoint_metrics_not_seen_before_auditor_code=True,audit_limits=dict(CTC_per_target_absolute_difference=1e-6,GPU_same_hardware_logit_difference=0,maximum_seconds=300),full_gradient_trajectory_replay_not_claimed=True))
registration_commit('E405_AUDIT_V1',paths+[p.as_posix(),'tools/freeze_E405_audit.py'],'Freeze independent saved-model/logit/draw-count audit of fixed paired/mispaired medieval learning');print('E405 audit frozen')
