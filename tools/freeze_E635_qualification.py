from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E635_preregistration.json')['bindings']);check_guard('E635_FAST_BOOLEAN_QUALIFICATION');assert load('results/E635/v1/QUAL/summary.json')['status']=='COMPLETE_EXECUTION';p=Path('data/metadata/E635_qualification_output_freeze.json');assert not p.exists();paths=[x.as_posix() for x in Path('results/E635/v1/QUAL').rglob('*') if x.is_file()];dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),before_independent_full_key_and_core_audit=True,bindings={x:sha(x) for x in paths}))
