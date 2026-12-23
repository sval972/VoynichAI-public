from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
from tools.research_checkpoint_helpers import registration_commit
paths=['tools/verify_E412_native_block_fit.py','data/metadata/E412_preregistration.json']+[p.as_posix() for p in Path('results/E412/v1').rglob('*') if p.is_file()];p=Path('data/metadata/E412_audit_freeze_v1.json');assert not p.exists();dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={v:sha(v) for v in paths},producer_summary_and_progress_seen_before_auditor_design=True,independent_forward_key_root_and_sort_group_checks=True,maximum_cooperative_seconds=600,no_adopted_native_key_language_or_reading=True));registration_commit('E412_AUDIT_V1',paths+[p.as_posix(),'tools/freeze_E412_audit.py'],'Freeze every-candidate native structural audit and unknown-truth reading-group checks');print('E412 audit frozen')
