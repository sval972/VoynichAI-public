from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','input_freeze','blind_code_freeze','blind_output_freeze','oracle_receipt_amendment_v2']:verify_bindings(load('data/metadata/E644_'+n+'.json')['bindings'])
check_guard('E644_EXISTING_ORACLE_PACK_VERIFICATION');assert load('results/E644/v1/ORACLE_INPUT/independent_existing_pack_verification_v2.json')['all_complete'];paths=[q.as_posix() for q in Path('results/E644/v1/ORACLE_INPUT').iterdir() if q.is_file()]+['results/E644/v1/BLIND/independent_blind_audit.json','data/metadata/E644_oracle_receipt_amendment_v2.json','logs/E644_oracle_freeze_missing_receipt_failure_v1.json'];p=Path('data/metadata/E644_oracle_input_freeze.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_assisted_search=True,original_pack_creation_outside_guard_disclosed=True,verification_guard='E644_EXISTING_ORACLE_PACK_VERIFICATION',no_regeneration_or_input_change=True))
