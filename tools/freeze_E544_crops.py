from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E544_preregistration.json')['bindings']);check_guard('E544_SOURCEFREE_EXACT_PIXEL_CROP_QUALIFICATION');target=Path('data/metadata/E544_output_binding_v1.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_audit=True,bindings={p.as_posix():sha(p) for p in Path('results/E544/v1').rglob('*') if p.is_file()}))
