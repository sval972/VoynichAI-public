from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E704_prediction_freeze.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    paths=['tools/evaluate_E704_word_divisions.py','tools/audit_E704_known_letter_divisions.py','tools/freeze_E704_evaluation_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage in ['output','audit']:
    verify_bindings(load('data/metadata/E704_evaluation_code_freeze.json')['bindings']);folder,guard={'output':('EVALUATION','E704_FROZEN_REFERENCE_CUT_EVALUATION'),'audit':('AUDIT','E704_INDEPENDENT_REVERSE_AND_METRIC_AUDIT')}[stage];check_guard(guard);paths=[p.as_posix() for p in Path('results/E704/v1',folder).iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E704_evaluation_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={s:sha(s) for s in paths},predictions_previously_frozen=True))
