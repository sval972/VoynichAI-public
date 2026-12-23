from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/E601_preregistration.json','data/metadata/E601_input_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E601_EXPANDED_NATIVE_OPTION_DECISIONS');p=Path('data/metadata/E601_output_freeze.json');assert not p.exists();paths=[s.as_posix() for s in Path('results/E601/v1').rglob('*') if s.is_file()];dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_expanded_native_literal_audit=True,bindings={s:sha(s) for s in paths}))
