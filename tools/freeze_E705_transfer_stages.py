from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze']:verify_bindings(load('data/metadata/E705_'+n+'.json')['bindings'])
stage=sys.argv[1]
if stage=='transfer_code':
    paths=['tools/extract_E705_frozen_keysets.py','tools/prepare_E705_future_inputs.py','tools/run_E705_frozen_key_predictions.py','tools/freeze_E705_transfer_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage in ['keysets','input','prediction']:
    verify_bindings(load('data/metadata/E705_transfer_code_freeze.json')['bindings']);folder,guard={'keysets':('KEYSETS','E705_ALL_FROZEN_BEST_KEYSET_EXTRACTION'),'input':('INPUT','E705_NEW_FUTURE_SOURCE_INPUTS'),'prediction':('PREDICTIONS','E705_FROZEN_KEY_FUTURE_FORECASTS')}[stage];check_guard(guard);paths=[p.as_posix() for p in Path('results/E705/v1',folder).rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E705_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={s:sha(s) for s in paths},stage=stage,predictions_before_future_label_evaluation=stage=='prediction'))
