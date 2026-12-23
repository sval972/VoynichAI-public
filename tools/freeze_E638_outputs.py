from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E638_preregistration.json')['bindings']);check_guard('E638_BLIND_SPARSE_CONTROL_CURRICULUM');p=Path('data/metadata/E638_output_freeze.json');assert not p.exists();paths=[p.as_posix() for p in Path('results/E638/v1').rglob('*') if p.is_file()];dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_independent_audit=True,before_audit_worker_teacher_parsing=True,root_prior_exposure_disclosed=True))
