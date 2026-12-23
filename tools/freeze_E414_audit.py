from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
from tools.research_checkpoint_helpers import registration_commit
paths=['tools/verify_E414_canonical_unit_lexical.py','data/metadata/E414_preregistration.json']+[p.as_posix() for p in Path('results/E414/v1').rglob('*') if p.is_file()];p=Path('data/metadata/E414_audit_freeze_v1.json');assert not p.exists();dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={v:sha(v) for v in paths},producer_counts_seen_before_auditor_design=True,independent_finite_forward_injective_assignments=True,independent_native_fixed_root_join=True,maximum_phase_seconds=300));registration_commit('E414_AUDIT_V1',paths+[p.as_posix(),'tools/freeze_E414_audit.py'],'Freeze exact atomic-unit adapter and independent native root-join audit');print('E414 audit frozen')
