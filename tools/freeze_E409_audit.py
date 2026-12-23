from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
from tools.research_checkpoint_helpers import registration_commit
paths=['tools/verify_E409_bitset_qualification.py','data/metadata/E409_preregistration.json']+[p.as_posix() for p in Path('results/E409/v1').rglob('*') if p.is_file()];p=Path('data/metadata/E409_audit_freeze_v1.json');assert not p.exists();dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={v:sha(v) for v in paths},producer_summary_seen_before_auditor_design=True,independent_finite_forward_oracle_with_exact_implementation_replay=True,maximum_seconds=180));registration_commit('E409_AUDIT_V1',paths+[p.as_posix(),'tools/freeze_E409_audit.py'],'Freeze finite forward-oracle and capped-output audit of the exact bounded bitset implementation');print('E409 audit frozen')
