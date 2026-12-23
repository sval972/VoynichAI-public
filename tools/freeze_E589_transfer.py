from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/E589_preregistration.json','data/metadata/E589_input_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E589_PARTIAL_SUPPORT_KNOWN_TRANSFER');target=Path('data/metadata/E589_output_freeze.json');assert not target.exists();paths=[s.as_posix() for s in Path('results/E589/v1').rglob('*') if s.is_file()];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_literal_and_prior_comparison_audit=True,bindings={s:sha(s) for s in paths}))
