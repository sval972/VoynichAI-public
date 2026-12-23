from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/LR065_preregistration.json','data/metadata/LR065_window_amendment_v1.json','data/metadata/LR065_app_request_freeze.json','data/metadata/LR065_metadata_request_freeze.json','data/metadata/LR065_manifest_request_freeze.json']:verify_bindings(load(p)['bindings'])
for tag in ['LR065_EXPLICIT_APPLICATION_SOURCE','LR065_TRACED_OBJECT_METADATA','LR065_TRACED_MANIFEST_METADATA']:check_guard(tag)
target=Path('data/metadata/LR065_output_freeze.json');assert not target.exists();paths=[s.as_posix() for d in ['results/LR065/v1','literature/raw/LR065'] for s in Path(d).rglob('*') if s.is_file()];paths+=['tools/verify_LR065_complete_trace.py','tools/freeze_LR065_complete_outputs.py'];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_request_source_audit=True,bindings={s:sha(s) for s in paths}))
