from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E690_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    paths=['src/corpus/whitespace_word_runs.py','src/statistics/boundary_window_features.py','tools/E690_independent_windows.py','tests/test_whitespace_window_features.py','tools/run_E690_window_qualification.py','tools/freeze_E690_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage=='qualification':
    verify_bindings(load('data/metadata/E690_code_freeze.json')['bindings']);check_guard('E690_SOURCEFREE_BOUNDARY_WINDOW_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E690/v1/QUALIFICATION').iterdir() if p.is_file()]
else:raise ValueError(stage)
dest=Path('data/metadata/E690_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},before_medical_source_runs_or_windows=True))
