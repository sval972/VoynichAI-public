from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E511_preregistration.json')['bindings']);p=Path('data/metadata/E511_output_binding_v1.json');assert not p.exists();paths=[q for par in ['results/E511/v1','data/raw/E511_DCS_TRAIN_chapters'] for q in Path(par).rglob('*') if q.is_file()];dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={q.as_posix():sha(q) for q in paths},before_independent_audit=True))
