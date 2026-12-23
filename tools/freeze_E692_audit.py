from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['qualification_freeze','examples_output_freeze']:verify_bindings(load('data/metadata/E692_'+n+'.json')['bindings'])
paths=['tools/verify_E692_joint_stream.py','tools/freeze_E692_audit.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths];dest=Path('data/metadata/E692_audit_code_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},after_all_qualification_and_example_outputs_frozen=True))
