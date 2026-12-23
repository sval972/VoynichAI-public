from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/E586_preregistration.json','data/metadata/E586_input_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E586_FINITE_SUPPORT_MATRIX');target=Path('data/metadata/E586_output_freeze.json');assert not target.exists();paths=[s.as_posix() for s in Path('results/E586/v1').rglob('*') if s.is_file()];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_literal_capacity_audit=True,bindings={s:sha(s) for s in paths}))
