from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E697_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    paths=['tools/prepare_E697_books.py','tools/prepare_E697_inputs.py','tools/run_E697_unanchored_predictions.py','tools/freeze_E697_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage in ['books','input','prediction']:
    verify_bindings(load('data/metadata/E697_code_freeze.json')['bindings']);folder,guard={'books':('DESIGN','E697_NEW_CODEBOOKS_BEFORE_PASSAGES'),'input':('INPUT','E697_NEW_UNANCHORED_FIXED_INPUTS'),'prediction':('PREDICTIONS','E697_BOUNDED_UNANCHORED_KEY_SEARCH')}[stage];check_guard(guard);paths=[p.as_posix() for p in Path('results/E697/v1',folder).rglob('*') if p.is_file()]
else:raise ValueError(stage)
dest=Path('data/metadata/E697_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},stage=stage,predictions_before_truth_evaluation=stage=='prediction'))
