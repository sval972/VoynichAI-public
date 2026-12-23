from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/LR060_preregistration.json');verify_bindings(p['bindings']);check_guard('LR060_PALEOGRAPHY_METADATA');target=Path('data/metadata/LR060_output_binding_v1.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_audit=True,bindings={s.as_posix():sha(s) for root in ['results/LR060','literature/raw/LR060'] for s in Path(root).rglob('*') if s.is_file()}))
