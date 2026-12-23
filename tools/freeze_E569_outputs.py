from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E569_preregistration.json')['bindings']);verify_bindings(load('data/metadata/E569_solver_input_freeze.json')['bindings']);check_guard('E569_SOURCE_FREE_INVERSE_CODEWORD_CONTROLS');paths=[s.as_posix() for s in Path('results/E569/v1').rglob('*') if s.is_file()];target=Path('data/metadata/E569_output_freeze.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_criterion_key_and_parse_audit=True,bindings={s:sha(s) for s in paths}))
