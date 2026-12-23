from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','output_freeze']:verify_bindings(load('data/metadata/E640_'+n+'.json')['bindings'])
check_guard('E640_SOURCEFREE_REFUTATION_QUALIFICATION');paths=['tools/derive_E640_independent_audit.py','tools/verify_E640_refutation_qualification.py','tools/freeze_E640_audit.py','data/metadata/E640_audit_derivation_receipt.json','tools/verify_E633_boolean_qualification.py'];p=Path('data/metadata/E640_audit_method_freeze.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_independent_audit=True,no_new_engine_import=True))
