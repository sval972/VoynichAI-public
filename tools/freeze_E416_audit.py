from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
from tools.research_checkpoint_helpers import registration_commit
paths=['tools/verify_E416_native_source_routes.py','data/metadata/E416_preregistration.json']+[p.as_posix() for p in Path('results/E416/v1').rglob('*') if p.is_file()];p=Path('data/metadata/E416_audit_freeze_v1.json');assert not p.exists();dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={v:sha(v) for v in paths},producer_native_counts_seen_before_auditor_design=True,independent_source_forward_routes_and_every_fixed_route_root_join=True,maximum_phase_seconds=600));registration_commit('E416_AUDIT_V1',paths+[p.as_posix(),'tools/freeze_E416_audit.py'],'Freeze all source-route native answer sets, canonical identity and independent root-join audits');print('E416 audit frozen')
