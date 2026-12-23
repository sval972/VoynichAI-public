from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E700_prediction_freeze.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    paths=['tools/evaluate_E700_neighbor_preferences.py','tools/audit_E700_source_models_and_scores.py','tools/freeze_E700_evaluation_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage in ['output','audit']:
    verify_bindings(load('data/metadata/E700_evaluation_code_freeze.json')['bindings']);folder,guard={'output':('EVALUATION','E700_FROZEN_TEACHER_NEIGHBOR_COMPARISON'),'audit':('AUDIT','E700_INDEPENDENT_SOURCE_MODEL_AND_ALL_SCORE_AUDIT')}[stage];check_guard(guard);paths=[p.as_posix() for p in Path('results/E700/v1',folder).iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E700_evaluation_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={s:sha(s) for s in paths},predictions_frozen_before_truth_evaluation=True))
