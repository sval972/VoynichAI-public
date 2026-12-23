from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E627_preregistration.json')['bindings']);check_guard('E627_BOUND_ROW_BITSET_QUALIFICATION');assert load('results/E627/v1/summary.json')['status']=='COMPLETE_EXECUTION'
p=Path('data/metadata/E627_output_freeze.json');assert not p.exists();paths=[x.as_posix() for x in Path('results/E627/v1').rglob('*') if x.is_file()];dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),before_independent_audit=True,bindings={x:sha(x) for x in paths}))
