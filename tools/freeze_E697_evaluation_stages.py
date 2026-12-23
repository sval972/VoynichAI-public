from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E697_prediction_freeze.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    paths=['tools/evaluate_E697_unanchored.py','tools/audit_E697_unanchored_transfer.py','tools/freeze_E697_evaluation_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage in ['output','audit']:
    verify_bindings(load('data/metadata/E697_evaluation_code_freeze.json')['bindings']);folder,guard={'output':('EVALUATION','E697_FROZEN_TRUTH_EVALUATION'),'audit':('AUDIT','E697_INDEPENDENT_FULL_SEARCH_REPLAY')}[stage];check_guard(guard);paths=[p.as_posix() for p in Path('results/E697/v1',folder).iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E697_evaluation_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={s:sha(s) for s in paths},stage=stage,predictions_previously_frozen=True))
