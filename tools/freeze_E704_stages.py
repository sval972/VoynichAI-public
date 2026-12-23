from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E704_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    paths=['src/statistics/boundary_recovery_metrics.py','tests/test_boundary_recovery_metrics.py','tools/prepare_E704_known_letter_inputs.py','tools/run_E704_word_division_predictions.py','tools/freeze_E704_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage in ['input','prediction']:
    verify_bindings(load('data/metadata/E704_code_freeze.json')['bindings']);folder,guard={'input':('INPUT','E704_NEW_KNOWN_LETTER_INPUTS'),'prediction':('PREDICTIONS','E704_FROZEN_MODEL_WORD_DIVISION_PREDICTIONS')}[stage];check_guard(guard);paths=[p.as_posix() for p in Path('results/E704/v1',folder).iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E704_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={s:sha(s) for s in paths},oracle_letters_supplied=True,predictions_before_reference_comparison=stage=='prediction'))
