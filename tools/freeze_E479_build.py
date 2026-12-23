from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=Path('data/metadata/E479_completed_build_binding_v1.json');assert not p.exists()
verify_bindings(load('data/metadata/E479_preregistration.json')['bindings'])
paths=sorted(v.as_posix() for parent in ['results/E479/v1','papers/component_cipher_controls/v0.8']
             for v in Path(parent).rglob('*') if v.is_file() and v.name not in ['audit_status.md','readiness.md'])
paths.append('reports/E479_INTERNAL_METHODS_V08_REPORT.md')
dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={v:sha(v) for v in paths},
 before_figure_view_and_independent_audit=True,
 pending_presentation_status_files_excluded_and_updated_only_after_audit=True))
