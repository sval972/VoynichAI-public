from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
paths=['experiments/LR065_TARGETED_WINDOW_AMENDMENT_V1.md','tools/inspect_LR065_unused_windows_v1.py','tools/freeze_LR065_window_amendment_v1.py','results/LR065/v1/old_module_targeted_windows.json','literature/raw/LR064/viewer_module.body'];target=Path('data/metadata/LR065_window_amendment_v1.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_additional_inspection=True,bindings={s:sha(s) for s in paths}))
