from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E690_evaluation_output_freeze.json')['bindings']);paths=['tools/verify_E690_source_boundaries.py','tools/freeze_E690_audit.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths];dest=Path('data/metadata/E690_audit_code_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},after_source_and_evaluation_outputs_frozen=True))
