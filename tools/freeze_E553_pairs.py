from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E553_pair_stage_binding.json')['bindings']);check_guard('E553_FIXED_ADDITIONAL_TRAIN_FRAME_PAIRS');target=Path('data/metadata/E553_pair_output_binding.json');assert not target.exists();paths=[s.as_posix() for s in Path('results/E553/pairs').rglob('*') if s.is_file()]+['data/metadata/E553_native_processing_exposure.json'];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_pair_audit=True,bindings={s:sha(s) for s in paths}))
