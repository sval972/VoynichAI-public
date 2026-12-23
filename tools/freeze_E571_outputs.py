from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E571_preregistration.json')['bindings']);check_guard('E571_PARTIAL_INVERSE_FAMILY_MATRIX');paths=[s.as_posix() for s in Path('results/E571/v1').rglob('*') if s.is_file()];target=Path('data/metadata/E571_output_freeze.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_full_completion_coverage_audit=True,bindings={s:sha(s) for s in paths}))
