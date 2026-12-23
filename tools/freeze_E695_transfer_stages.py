from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze']:verify_bindings(load('data/metadata/E695_'+n+'.json')['bindings'])
stage=sys.argv[1]
if stage=='transfer_code':
    paths=['tools/prepare_E695_models.py','tools/prepare_E695_inputs.py','tools/run_E695_exact_key_preferences.py','tools/freeze_E695_transfer_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage in ['models','input','prediction']:
    verify_bindings(load('data/metadata/E695_transfer_code_freeze.json')['bindings']);folder,guard={'models':('MODELS','E695_FIRST20K_MODELS_AND_CODEBOOKS'),'input':('INPUT','E695_NEW_FIXED_PASSAGE_INPUTS'),'prediction':('PREDICTIONS','E695_EXACT_DICTIONARY_FREE_KEY_SEARCH')}[stage];check_guard(guard);paths=[p.as_posix() for p in Path('results/E695/v1',folder).rglob('*') if p.is_file()]
else:raise ValueError(stage)
dest=Path('data/metadata/E695_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},stage=stage,predictions_frozen_before_truth_evaluation=stage=='prediction'))
