from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E693_prediction_freeze.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    paths=['tools/evaluate_E693_transfer.py','tools/audit_E693_inputs_and_predictions.py','tools/freeze_E693_evaluation_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage in ['output','audit']:
    verify_bindings(load('data/metadata/E693_evaluation_code_freeze.json')['bindings']);folder,guard={'output':('EVALUATION','E693_FIXED_TRUTH_EVALUATION'),'audit':('AUDIT','E693_INDEPENDENT_FULL_TRANSFER_AUDIT')}[stage];check_guard(guard);paths=[p.as_posix() for p in Path('results/E693/v1',folder).iterdir() if p.is_file()]
else:raise ValueError(stage)
dest=Path('data/metadata/E693_evaluation_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},stage=stage,producer_predictions_already_frozen=True))
