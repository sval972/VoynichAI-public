from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E532_pipeline_v3_qualification_binding.json')['bindings']);check_guard('E532_PIPELINE_V3_SOURCEFREE_DRIVER_QUALIFICATION');target=Path('data/metadata/E532_pipeline_v3_qualification_output_binding.json');assert not target.exists()
dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={s.as_posix():sha(s) for root in ['results/E532/qualification_v3','cache/E532_pipeline_qualification'] for s in Path(root).rglob('*') if s.is_file()}))
