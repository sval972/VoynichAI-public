from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import check_guard,verify_bindings
p=Path('data/metadata/E430_completed_producer_binding_v1.json');assert not p.exists();assert load('results/E430/v1/producer_summary.json')['status']=='pass';check_guard('E430_WIDTH_INTERVENTION');verify_bindings(load('data/metadata/E430_preregistration.json')['bindings']);paths=sorted(q.as_posix() for q in Path('results/E430/v1').rglob('*') if q.is_file());dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={q:sha(q) for q in paths},before_endpoint_audit=True))
