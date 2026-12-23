from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E568_geometry_binding.json')['bindings']);check_guard('E568_TWO_FIXED_NATIVE_FRAME_GEOMETRY');paths=[s.as_posix() for s in Path('results/E568/geometry').rglob('*') if s.is_file()];target=Path('data/metadata/E568_geometry_output_freeze.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_native_pixel_and_geometry_audit=True,bindings={s:sha(s) for s in paths}))
