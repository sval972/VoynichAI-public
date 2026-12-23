from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E688_native_output_freeze.json')['bindings']);paths=['tools/verify_E688_shapes_and_native.py','tools/freeze_E688_audit.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths];dest=Path('data/metadata/E688_audit_code_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},after_native_outputs_frozen=True))
