from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','oracle_code_freeze','oracle_output_freeze']:verify_bindings(load('data/metadata/E700_'+n+'.json')['bindings'])
stage=sys.argv[1]
if stage=='transfer_code':
    paths=['src/statistics/teacher_key_neighbors.py','tests/test_teacher_key_neighbors.py','tools/run_E700_neighbor_qualification.py','tools/prepare_E700_models_and_books.py','tools/prepare_E700_neighborhood_inputs.py','tools/run_E700_frozen_candidate_scores.py','tools/freeze_E700_transfer_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage in ['neighbor','models','input','prediction']:
    verify_bindings(load('data/metadata/E700_transfer_code_freeze.json')['bindings']);folder,guard={'neighbor':('NEIGHBOR_QUALIFICATION','E700_COMPLETE_NEIGHBOR_QUALIFICATION'),'models':('MODELS','E700_SPACE_MODELS_BEFORE_PROBE_VALUES'),'input':('INPUT','E700_NEW_FIXED_NEIGHBORHOOD_INPUTS'),'prediction':('PREDICTIONS','E700_FIXED_MODEL_NEIGHBORHOOD_SCORES')}[stage];check_guard(guard);paths=[p.as_posix() for p in Path('results/E700/v1',folder).rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E700_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={s:sha(s) for s in paths},stage=stage,predictions_before_truth_evaluation=stage=='prediction'))
