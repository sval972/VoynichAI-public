from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E686_preregistration.json')['bindings']);paths=['tools/acquire_E686_master.py','tools/freeze_E686_acquisition.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths];dest=Path('data/metadata/E686_acquisition_code_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},before_first_master_request=True))
