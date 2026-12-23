from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
from tools.research_checkpoint_helpers import registration_commit
paths=['tools/verify_E408_reader_diagnosis.py','data/metadata/E408_preregistration.json']+[p.as_posix() for p in Path('results/E408/v1').rglob('*') if p.is_file()];p=Path('data/metadata/E408_audit_freeze_v1.json');assert not p.exists();dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={v:sha(v) for v in paths},producer_summary_and_single_primed_view_seen_before_auditor_design=True,maximum_statistic_difference=1e-12,maximum_seconds=180,independent_paleographic_reading_not_claimed=True));registration_commit('E408_AUDIT_V1',paths+[p.as_posix(),'tools/freeze_E408_audit.py'],'Freeze independent TRAIN-only blank-probability/gradient/geometry/pixel audit after declared primed view');print('E408 audit frozen')
