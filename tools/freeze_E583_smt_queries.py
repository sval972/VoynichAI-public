from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/E583_preregistration.json','data/metadata/E583_input_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E583_INDEPENDENT_SMT_FINITE_MATRIX');target=Path('data/metadata/E583_output_freeze.json');assert not target.exists();paths=[s.as_posix() for s in Path('results/E583/v1').rglob('*') if s.is_file()];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_literal_key_audit=True,bindings={s:sha(s) for s in paths}))
