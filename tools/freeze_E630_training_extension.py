from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E630_preregistration.json')['bindings']);check_guard('E630_NEXT_TRAIN_TYPES');paths=[x.as_posix() for x in Path('results/E630/v1').rglob('*') if x.is_file()]+['data/metadata/E630_TRAIN_exposure.json'];p=Path('data/metadata/E630_output_freeze.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),before_independent_audit=True,bindings={x:sha(x) for x in paths}))
