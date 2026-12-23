from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E555_preregistration.json')['bindings']);check_guard('E555_FIXED_ORIGINAL_RING_MEMBERSHIPS');target=Path('data/metadata/E555_output_binding.json');assert not target.exists();paths=[s.as_posix() for folder in ['results/E555/qualification','results/E555/v1'] for s in Path(folder).rglob('*') if s.is_file()]+['data/metadata/E555_metadata_processing_exposure.json'];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_geometry_audit=True,bindings={s:sha(s) for s in paths}))
