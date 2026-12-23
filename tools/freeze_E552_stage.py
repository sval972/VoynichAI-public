from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
stage=sys.argv[1];assert stage in ['qualification','native'];verify_bindings(load('data/metadata/E552_preregistration.json')['bindings']);check_guard('E552_SOURCEFREE_PIXEL_PATH_QUALIFICATION' if stage=='qualification' else 'E552_FIXED_NATIVE_PIXEL_PATHS');folder=Path('results/E552/qualification' if stage=='qualification' else 'results/E552/v1');target=Path('data/metadata/E552_'+stage+'_output_binding.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_native_if_qualification_or_independent_audit=True,bindings={s.as_posix():sha(s) for s in folder.rglob('*') if s.is_file()}))
