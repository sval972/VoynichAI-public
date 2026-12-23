from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E556_preregistration.json')['bindings']);check_guard('E556_SELECTED_TRAIN_COMPONENT_AVAILABILITY');target=Path('data/metadata/E556_output_binding.json');assert not target.exists();paths=[s.as_posix() for s in Path('results/E556/v1').rglob('*') if s.is_file()]+['data/metadata/E556_component_metadata_exposure.json'];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_selected_source_audit=True,bindings={s:sha(s) for s in paths}))
