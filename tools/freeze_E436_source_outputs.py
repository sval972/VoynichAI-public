from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=Path('data/metadata/E436_acquired_source_binding_v1.json');assert not p.exists();verify_bindings(load('data/metadata/E436_preregistration.json')['bindings']);paths=[q.as_posix() for parent in ['data/raw/E436_TRAIN_frame','results/E436/v1'] for q in Path(parent).rglob('*') if q.is_file()];dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={q:sha(q) for q in sorted(paths)},before_any_view_crop_or_audit=True,status=load('results/E436/v1/producer_summary.json')['status']))
