from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='code':paths=['tools/prepare_E748_no_proof.py','tools/E748_shutdown_worker.py','tools/run_E748_shutdown_matrix.py','tools/freeze_E748_stages.py','src/statistics/pinned_sat_adapter_no_proof.py','src/statistics/pinned_sat_adapter.py','data/metadata/E748_adapter_copy.json']
elif stage=='output':paths=[p.as_posix() for p in Path('results/E748/v1').rglob('*') if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E748_shutdown.py']
else:raise ValueError(stage)
p=Path('data/metadata/E748_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths}))
