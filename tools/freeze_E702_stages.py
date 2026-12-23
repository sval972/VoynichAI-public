from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E702_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    paths=['tools/prepare_E702_books.py','tools/prepare_E702_paired_inputs.py','tools/run_E702_paired_unanchored_search.py','tools/freeze_E702_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage in ['books','input','prediction']:
    verify_bindings(load('data/metadata/E702_code_freeze.json')['bindings']);folder,guard={'books':('DESIGN','E702_PRIVATE_BOOKS_BEFORE_NEW_VALUES'),'input':('INPUT','E702_NEW_PAIRED_LONG_SOURCE_INPUTS'),'prediction':('PREDICTIONS','E702_PAIRED_UNANCHORED_BASE_SPACE_SEARCH')}[stage];check_guard(guard);paths=[p.as_posix() for p in Path('results/E702/v1',folder).rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E702_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={s:sha(s) for s in paths},stage=stage,predictions_before_truth_evaluation=stage=='prediction'))
