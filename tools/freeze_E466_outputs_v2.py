from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=Path('data/metadata/E466_completed_outputs_binding_v2.json');assert not p.exists();verify_bindings(load('data/metadata/E466_preregistration.json')['bindings']);verify_bindings(load('data/metadata/E466_duplicate_correction_v2.json')['bindings']);paths=[q.as_posix() for q in Path('results/E466/v2').rglob('*') if q.is_file()];dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={q:sha(q) for q in sorted(paths)},before_independent_audit=True,original_failed_v1_unchanged=True))
