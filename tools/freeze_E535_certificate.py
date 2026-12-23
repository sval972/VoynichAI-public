from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E535_preregistration.json')['bindings']);check_guard('E535_CLOSED_LEXICON_REFINEMENT')
t=Path('data/metadata/E535_output_binding_v1.json');assert not t.exists()
dump(t,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_audit=True,bindings={s.as_posix():sha(s) for s in Path('results/E535/v1').rglob('*') if s.is_file()}))
