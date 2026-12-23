from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E624_preregistration.json')['bindings']);check_guard('E624_WORD_PATTERN_QUALIFICATION');assert load('results/E624/v1/summary.json')['status']=='COMPLETE_EXECUTION'
p=Path('data/metadata/E624_output_freeze.json');assert not p.exists();paths=[x.as_posix() for x in Path('results/E624/v1').rglob('*') if x.is_file()];dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),before_independent_audit=True,bindings={x:sha(x) for x in paths}))
