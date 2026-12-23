from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','output_freeze']:verify_bindings(load('data/metadata/E643_'+n+'.json')['bindings'])
check_guard('E643_SOURCEFREE_EXACT_LENGTH_QUALIFICATION');paths=['tools/verify_E643_fixed_length_qualification.py','tools/freeze_E643_audit.py'];p=Path('data/metadata/E643_audit_method_freeze.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_independent_audit=True,no_new_implementation_change=True))
