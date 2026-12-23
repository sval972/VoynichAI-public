from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E705_prediction_freeze.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    paths=['src/statistics/forecast_recovery_metrics.py','tests/test_forecast_recovery_metrics.py','tools/evaluate_E705_future_forecasts.py','tools/audit_E705_frozen_key_future_transfer.py','tools/freeze_E705_evaluation_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage in ['output','audit']:
    verify_bindings(load('data/metadata/E705_evaluation_code_freeze.json')['bindings']);folder,guard={'output':('EVALUATION','E705_FROZEN_FUTURE_TARGET_EVALUATION'),'audit':('AUDIT','E705_INDEPENDENT_FROZEN_KEY_FUTURE_AUDIT')}[stage];check_guard(guard);paths=[p.as_posix() for p in Path('results/E705/v1',folder).iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E705_evaluation_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={s:sha(s) for s in paths},predictions_frozen_before_target_comparison=True))
