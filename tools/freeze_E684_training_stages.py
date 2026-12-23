from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E684_'+n+'.json')['bindings'])
stage=sys.argv[1]
if stage=='training_code':
    paths=['tools/prepare_E684_training_inputs.py','tools/fit_E684_count_priors.py','tools/freeze_E684_training_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage=='training_input':
    verify_bindings(load('data/metadata/E684_training_code_freeze.json')['bindings']);check_guard('E684_TRAINING_ONLY_INPUT_SELECTION');paths=[p.as_posix() for p in Path('results/E684/v1/TRAIN_INPUT').iterdir() if p.is_file()]
elif stage=='model_output':
    verify_bindings(load('data/metadata/E684_training_input_freeze.json')['bindings']);check_guard('E684_FIXED_COUNT_PRIOR_TRAINING');paths=[p.as_posix() for p in Path('results/E684/v1/MODELS').iterdir() if p.is_file()]
elif stage=='prediction_code':
    verify_bindings(load('data/metadata/E684_model_output_freeze.json')['bindings']);paths=['tools/predict_E684_exact_prior_strings.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage=='prediction_output':
    verify_bindings(load('data/metadata/E684_prediction_code_freeze.json')['bindings']);check_guard('E684_EXACT_SOURCE_PRIOR_PREDICTIONS');paths=[p.as_posix() for p in Path('results/E684/v1/PREDICTIONS').iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E684_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},training_excludes_probe_parsing=True,predictions_before_probe_evaluation=True))
