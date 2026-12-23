from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E531_preregistration.json');verify_bindings(p['bindings']);check_guard('E531_RANGE_TRANSFER_READINESS');target=Path('data/metadata/E531_output_binding_v1.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_audit=True,bindings={s.as_posix():sha(s) for root in ['results/E531/v1','data/raw/E531_image_archive_probe'] for s in Path(root).rglob('*') if s.is_file()}))
