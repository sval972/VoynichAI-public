from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
from tools.research_checkpoint_helpers import registration_commit
paths=['tools/verify_E411_reading_equivalence.py','data/metadata/E411_preregistration.json']+[p.as_posix() for p in Path('results/E411/v1').rglob('*') if p.is_file()];p=Path('data/metadata/E411_audit_freeze_v1.json');assert not p.exists();dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={v:sha(v) for v in paths},producer_summary_seen_before_auditor_design=True,independent_algorithm='sort plaintext tuples and solution ordinals, run-length group; no producer grouping calls',maximum_cooperative_seconds=600));registration_commit('E411_AUDIT_V1',paths+[p.as_posix(),'tools/freeze_E411_audit.py'],'Freeze independent sort-based reading-equivalence audit with censored lower bounds preserved');print('E411 audit frozen')
