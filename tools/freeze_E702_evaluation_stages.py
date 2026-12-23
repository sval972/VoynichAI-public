from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E702_prediction_freeze.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    paths=['src/statistics/retained_recovery_diagnostics.py','tests/test_retained_recovery_diagnostics.py','tools/evaluate_E702_paired_recovery.py','tools/audit_E702_paired_results.py','tools/freeze_E702_evaluation_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage in ['output','audit']:
    verify_bindings(load('data/metadata/E702_evaluation_code_freeze.json')['bindings']);folder,guard={'output':('EVALUATION','E702_FROZEN_PAIRED_TRUTH_EVALUATION'),'audit':('AUDIT','E702_INDEPENDENT_PAIRED_FULL_SEARCH_AUDIT')}[stage];check_guard(guard);paths=[p.as_posix() for p in Path('results/E702/v1',folder).iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E702_evaluation_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={s:sha(s) for s in paths},predictions_previously_frozen=True))
