from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=Path('data/metadata/E440_acquired_sources_binding_v1.json');assert not p.exists();verify_bindings(load('data/metadata/E440_preregistration.json')['bindings']);paths=[q.as_posix() for parent in ['data/raw/E440_Yale_TRAIN','results/E440/v1'] for q in Path(parent).rglob('*') if q.is_file()];dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={q:sha(q) for q in sorted(paths)},before_any_manual_view_or_independent_audit=True,status=load('results/E440/v1/producer_summary.json')['status']))
