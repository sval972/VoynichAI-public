from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for name in ['preregistration','input_freeze']:verify_bindings(load('data/metadata/E620_'+name+'.json')['bindings'])
check_guard('E620_NATIVE_CONFLICT_SUBSETS');target=Path('data/metadata/E620_output_freeze.json');assert not target.exists();paths=[x.as_posix() for x in Path('results/E620/v1').rglob('*') if x.is_file()];dump(target,dict(created_utc=datetime.now(timezone.utc).isoformat(),before_independent_core_and_positive_subset_audit=True,bindings={x:sha(x) for x in paths}))
