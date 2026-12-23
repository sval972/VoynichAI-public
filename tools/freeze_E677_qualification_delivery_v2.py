from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['code_freeze','qualification_delivery_v2']:verify_bindings(load('data/metadata/E677_'+n+'.json')['bindings'])
check_guard('E677_MANIFEST_QUALIFICATION_DELIVERY_V2');paths=[p.as_posix() for p in Path('results/E677/v1/QUALIFICATION').iterdir() if p.is_file()]+['tools/freeze_E677_qualification_delivery_v2.py'];p=Path('data/metadata/E677_qualification_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_source_comparison=True,original_logical_directory_error_preserved=True))
