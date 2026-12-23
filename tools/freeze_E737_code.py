from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
paths=['src/corpus/zip_header_inventory.py','tests/test_zip_header_inventory.py','tools/run_E737_corridor_archive.py','tools/freeze_E737_code.py']
p=Path('data/metadata/E737_code_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={q:sha(q) for q in paths}))
