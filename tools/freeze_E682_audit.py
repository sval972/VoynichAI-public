from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E682_bridge_output_freeze.json')['bindings']);paths=['tools/verify_E682_caption_and_bridge.py','tools/freeze_E682_audit.py','tools/E680_independent_bridge.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths];p=Path('data/metadata/E682_audit_code_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_independent_audit=True))
