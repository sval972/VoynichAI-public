from pathlib import Path
import sys
from datetime import datetime,timezone
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
check_guard('E644_INDEPENDENT_ASSISTED_CALIBRATION_AUDIT')
verify_bindings(load('data/metadata/E644_assisted_output_freeze.json')['bindings'])
paths=['tools/verify_E644_comparison.py']+[p.as_posix() for k in ['COMPARISON','BLIND','ASSISTED'] for p in (Path('results/E644/v1')/k).glob('*.json')]
p=Path('data/metadata/E644_comparison_audit_freeze.json');assert not p.exists()
dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),retrospective_summary_method=True,before_audit=True,bindings={x:sha(x) for x in paths}))
