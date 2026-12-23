from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
p=Path('data/metadata/E635_matrix_code_freeze.json');assert not p.exists();paths=['tools/prepare_E635_matrix_readiness.py','tools/run_E635_fast_matrix.py','tools/freeze_E635_matrix_code.py','tools/freeze_E635_matrix_stages.py'];dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),before_matrix_readiness_and_fresh_replay=True,scope='Implementation of initially registered unchanged64case matrix, controls gate,15s/20mresources; no native data or hypothesis change',bindings={x:sha(x) for x in paths}))
