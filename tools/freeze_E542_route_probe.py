from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E542_preregistration.json')['bindings']);check_guard('E542_PUBLISHED_ROUTE_PAIRED_BYTE_PROBES');t=Path('data/metadata/E542_output_binding_v1.json');assert not t.exists()
dump(t,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_audit=True,bindings={p.as_posix():sha(p) for root in ['results/E542/v1','data/raw/E542_route_probes'] for p in Path(root).rglob('*') if p.is_file()}))
