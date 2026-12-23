from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E612_preregistration.json')['bindings']);check_guard('E612_INTERNAL_V011_BUILD');paths=[s.as_posix() for parent in ['results/E612/v1','papers/component_cipher_controls/v0.11'] for s in Path(parent).rglob('*') if s.is_file()];p=Path('data/metadata/E612_output_freeze.json');assert not p.exists();dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_v011_editorial_audit=True,bindings={s:sha(s) for s in paths}))
