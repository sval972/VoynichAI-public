from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
from tools.research_checkpoint_helpers import registration_commit
paths=['tools/verify_E417_resolution_geometry.py','tools/verify_E417_resolution_chains.py','data/metadata/E417_preregistration.json']+[p.as_posix() for p in Path('results/E417/v1').rglob('*') if p.is_file()];p=Path('data/metadata/E417_audit_freeze_v1.json');assert not p.exists();dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={v:sha(v) for v in paths},producer_summaries_seen_before_auditor_design=True,system_geometry_replay_then_Torch_chains_separate_ABIs=True,maximum_phase_seconds=300));registration_commit('E417_AUDIT_V1',paths+[p.as_posix(),'tools/freeze_E417_audit.py'],'Freeze raw-source-derived geometry and all source-free CPU/GPU gradient audits across separate runtimes');print('E417 audit frozen')
