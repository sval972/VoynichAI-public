from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E508_preregistration.json')['bindings']);p=Path('data/metadata/E508_completed_build_binding_v1.json');assert not p.exists();paths=[z for folder in ['results/E508/v1','papers/component_cipher_controls/v0.9'] for z in Path(folder).rglob('*') if z.is_file()];dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={q.as_posix():sha(q) for q in paths},before_independent_audit_and_figure_review=True))
