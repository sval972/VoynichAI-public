from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/LR074_preregistration.json')['bindings']);check_guard('LR074_LOCAL_RETAINED_LEAF_RECONCILIATION');paths=[p.as_posix() for p in Path('results/LR074/v1').iterdir() if p.is_file()];p=Path('data/metadata/LR074_output_freeze.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_independent_audit=True))
