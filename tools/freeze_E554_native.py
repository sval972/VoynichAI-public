from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E554_code_stage_binding.json')['bindings']);check_guard('E554_UNCHANGED_ADDITIONAL_TRAIN_PIXEL_PATHS');target=Path('data/metadata/E554_native_output_binding.json');assert not target.exists();paths=[s.as_posix() for s in Path('results/E554/v1').rglob('*') if s.is_file()]+['data/metadata/E554_native_processing_exposure.json'];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_manual_role_views_and_independent_audit=True,bindings={s:sha(s) for s in paths}))
