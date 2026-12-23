from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','preparation_code_freeze','input_freeze','blind_code_freeze','blind_output_freeze']:verify_bindings(load('data/metadata/E644_'+n+'.json')['bindings'])
check_guard('E644_FRESH_BLIND_CALIBRATION');paths=['tools/E644_literal_calibration_audit.py','tools/verify_E644_blind.py','tools/freeze_E644_blind_audit.py'];p=Path('data/metadata/E644_blind_audit_method_freeze.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_blind_teacher_audit=True))
