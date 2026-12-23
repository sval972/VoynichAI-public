from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='acquisition_code':paths=['tools/acquire_E747_backend.py','tools/freeze_E747_stages.py','src/corpus/http_entity_retention.py','src/corpus/retained_transfer.py']
elif stage=='inspection_code':paths=['tools/inspect_E747_backend.py']
elif stage=='qualification_code':paths=['tools/run_E747_backend_qualification.py','src/statistics/pinned_sat_adapter.py','tests/test_pinned_sat_adapter.py']
elif stage=='output':paths=[p.as_posix() for p in Path('results/E747/v1/qualification').rglob('*') if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E747_backend.py']
else:raise ValueError(stage)
p=Path('data/metadata/E747_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths}))
