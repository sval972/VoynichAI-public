from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E525_preregistration.json');verify_bindings(p['bindings']);verify_bindings(p['runtime_bindings']);verify_bindings(load('data/metadata/E525_source_binding_v1.json')['bindings']);check_guard('E525_FROZEN_VAL_EVALUATION');target=Path('data/metadata/E525_output_binding_v1.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_audit=True,bindings={s.as_posix():sha(s) for s in Path('results/E525/v1').rglob('*') if s.is_file()}))
