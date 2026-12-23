from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','exact_count_adapter_binding','qualification_code_freeze','qualification_output_freeze']:verify_bindings(load('data/metadata/E693_'+n+'.json')['bindings'])
stage=sys.argv[1]
if stage=='transfer_code':
    paths=['tools/prepare_E693_design.py','tools/prepare_E693_transfer_inputs.py','tools/run_E693_transfer_predictions.py','tools/freeze_E693_transfer_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage in ['design','input','prediction']:
    verify_bindings(load('data/metadata/E693_transfer_code_freeze.json')['bindings']);folder,guard={'design':('DESIGN','E693_DESIGN_ONLY_PREPARATION'),'input':('INPUT','E693_FIXED_INPUT_PREPARATION'),'prediction':('PREDICTIONS','E693_FIXED_TRANSFER_SEARCH')}[stage];check_guard(guard);paths=[p.as_posix() for p in Path('results/E693/v1',folder).iterdir() if p.is_file()]
else:raise ValueError(stage)
dest=Path('data/metadata/E693_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},stage=stage,predictions_before_truth_evaluation=stage=='prediction'))
