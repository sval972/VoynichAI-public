from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E610_preregistration.json')['bindings']);check_guard('E610_EIGHTEEN_GROUP_PACKAGING');p=Path('data/metadata/E610_output_freeze.json');assert not p.exists();paths=[s.as_posix() for s in Path('results/E610/v1').iterdir() if s.is_file()];dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_eighteen_group_input_audit=True,bindings={s:sha(s) for s in paths}))
