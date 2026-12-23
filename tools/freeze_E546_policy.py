from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E546_preregistration.json')['bindings']);check_guard('E546_SOURCEFREE_FIXED_FRAME_ZERO_QUALIFICATION');target=Path('data/metadata/E546_qualification_output_binding.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_audit=True,bindings={s.as_posix():sha(s) for s in Path('results/E546/qualification').rglob('*') if s.is_file()}))
