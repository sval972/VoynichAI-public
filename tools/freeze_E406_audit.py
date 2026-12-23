from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import registration_commit
paths=['tools/verify_E406_block_qualification.py','results/E406/v1/all_cases.jsonl.gz','results/E406/v1/domain.json','results/E406/v1/producer_summary.json','results/E406/v1/capped_controls.json','data/metadata/E406_preregistration.json'];p=Path('data/metadata/E406_audit_freeze_v1.json');assert not p.exists()
dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={v:sha(v) for v in paths},producer_summary_seen_before_auditor_design=True,independent_algorithm='enumerate prefix-free injective keys, forward-parse queries; no producer segmentation/map/join calls',maximum_seconds=180))
registration_commit('E406',paths+[p.as_posix(),'tools/freeze_E406_audit.py'],'Freeze independent exhaustive forward-key audit after disclosed producer summary exposure');print('E406 audit frozen')
