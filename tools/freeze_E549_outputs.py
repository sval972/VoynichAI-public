from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E549_preregistration.json')['bindings']);check_guard('E549_FIXED_F1R_BOX_CONTRAST');target=Path('data/metadata/E549_output_binding.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_native_audit=True,bindings={s.as_posix():sha(s) for s in Path('results/E549/v1').rglob('*') if s.is_file()}))
