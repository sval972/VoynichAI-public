from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E685_evaluation_output_freeze.json')['bindings'])
paths=['tools/verify_E685_masses_and_diagnostics.py','tools/freeze_E685_audit.py','tools/E685_residual_language_oracle.py']
for p in paths:ast.parse(Path(p).read_text(encoding='utf8'))
dest=Path('data/metadata/E685_audit_code_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},after_all_outputs_frozen=True))
