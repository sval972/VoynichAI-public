from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E705_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    paths=['src/statistics/frozen_literal_forecast.py','tests/test_frozen_literal_forecast.py','tools/E705_independent_literal_prediction.py','tools/run_E705_forecast_qualification.py','tools/freeze_E705_qualification_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage=='output':
    verify_bindings(load('data/metadata/E705_qualification_code_freeze.json')['bindings']);check_guard('E705_SOURCEFREE_FROZEN_KEY_FORECAST_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E705/v1/QUALIFICATION').iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E705_qualification_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={s:sha(s) for s in paths},before_future_source_values=True))
