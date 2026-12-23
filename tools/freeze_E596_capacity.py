from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E596_preregistration.json')['bindings']);check_guard('E596_TRAIN_CAPACITY_MATRIX_V2');target=Path('data/metadata/E596_output_freeze.json');assert not target.exists();paths=[s.as_posix() for s in Path('results/E596/v1').rglob('*') if s.is_file()];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_count_audit=True,bindings={s:sha(s) for s in paths}))
