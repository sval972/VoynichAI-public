from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=Path('data/metadata/E432_extracted_binding_v1.json');assert not p.exists();assert load('results/E432/source_v1/extraction_stage.json')['status']=='pass';check_guard('E432_VAL_EXTRACTION');verify_bindings(load('data/metadata/E432_preregistration.json')['bindings']);paths=sorted(q.as_posix() for q in Path('results/E432/source_v1').rglob('*') if q.is_file());dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={q:sha(q) for q in paths},before_source_audit_and_model_inference=True,evaluation_only=True))
