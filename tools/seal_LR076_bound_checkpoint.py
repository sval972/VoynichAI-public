from pathlib import Path
import sys,runpy
from datetime import datetime,timezone
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
b=load('data/metadata/LR076_candidate_schema_amendment_v2.json')['bindings'];checked=verify_bindings(b);p=Path('results/LR076/v2/schema_binding_confirmation.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),status='pass',bindings_freshly_checked=checked))
sys.argv=['tools/finalize_LR076_metadata_v2.py','seal'];runpy.run_path(sys.argv[0],run_name='__main__')
