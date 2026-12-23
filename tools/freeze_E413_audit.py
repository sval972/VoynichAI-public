from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
from tools.research_checkpoint_helpers import registration_commit
paths=['tools/verify_E413_source_unit_relation.py','data/metadata/E413_preregistration.json']+[p.as_posix() for p in Path('results/E413/v1').rglob('*') if p.is_file()];p=Path('data/metadata/E413_audit_freeze_v1.json');assert not p.exists();dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={v:sha(v) for v in paths},producer_summary_seen_before_auditor_design=True,independent_forward_code_sequence_enumeration=True,independent_canonical_occupancy_check=True,maximum_phase_seconds=180));registration_commit('E413_AUDIT_V1',paths+[p.as_posix(),'tools/freeze_E413_audit.py'],'Freeze source-codebook forward oracle, complete graph and canonical-priority checks');print('E413 audit frozen')
