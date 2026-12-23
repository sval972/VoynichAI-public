from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E551_preregistration.json')['bindings']);check_guard('E551_SELECTED_TRAIN_CATEGORY_LINEAGE');target=Path('data/metadata/E551_output_binding.json');assert not target.exists();paths=[s.as_posix() for s in Path('results/E551/v1').rglob('*') if s.is_file()]+['data/metadata/E551_category_unblinding_exposure.json'];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_source_lineage_audit=True,bindings={s:sha(s) for s in paths}))
