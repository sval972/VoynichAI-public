from pathlib import Path
import sys
from datetime import datetime,timezone
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
stage=sys.argv[1];verify_bindings(load('data/metadata/E648_code_freeze.json')['bindings'])
if stage=='preparation_method':
    check_guard('E648_INDEPENDENT_LOOP_QUALIFICATION_AUDIT');assert load('results/E648/v1/QUALIFICATION/independent_loop_audit.json')['all_complete'];paths=['tools/prepare_E648_controls.py','tools/verify_E648_input.py','tools/run_E648_blind_controls.py','tools/verify_E648_controls.py','results/E648/v1/QUALIFICATION/independent_loop_audit.json']
elif stage=='input':
    check_guard('E648_ANSWERFREE_CONTROL_PREPARATION');verify_bindings(load('data/metadata/E648_preparation_method_freeze.json')['bindings']);paths=[p.as_posix() for p in Path('results/E648/v1/INPUT').rglob('*') if p.is_file()]
elif stage=='control_method':
    check_guard('E648_INDEPENDENT_CONTROL_INPUT_AUDIT');verify_bindings(load('data/metadata/E648_input_freeze.json')['bindings']);paths=['tools/run_E648_blind_controls.py','tools/verify_E648_controls.py','results/E648/v1/INPUT/independent_input_audit.json']
elif stage=='control_output':
    check_guard('E648_BLIND_LENGTH_LEARNING_CONTROLS');verify_bindings(load('data/metadata/E648_control_method_freeze.json')['bindings']);paths=[p.as_posix() for p in Path('results/E648/v1/CONTROLS').rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E648_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),stage=stage,bindings={x:sha(x) for x in paths}))
