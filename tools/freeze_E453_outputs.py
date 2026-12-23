from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=Path('data/metadata/E453_completed_outputs_binding_v1.json');assert not p.exists();verify_bindings(load('data/metadata/E453_preregistration.json')['bindings']);paths=[q.as_posix() for q in Path('results/E453/v1').rglob('*') if q.is_file()];dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={q:sha(q) for q in sorted(paths)},before_independent_audit=True,no_annotation_transfer_or_manual_view=True))
