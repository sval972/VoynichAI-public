from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
stage=sys.argv[1];verify_bindings(load('data/metadata/E650_preregistration.json')['bindings'])
if stage=='qualification_code':paths=['src/statistics/word_identity_filter.py','tests/test_word_identity_filter.py','tools/run_E650_filter_qualification.py','tools/verify_E650_filter_qualification.py','tools/freeze_E650_stages.py']
elif stage=='qualification_output':
    verify_bindings(load('data/metadata/E650_qualification_code_freeze.json')['bindings']);check_guard('E650_SOURCEFREE_FILTER_QUALIFICATION')
    paths=[p.as_posix() for p in Path('results/E650/v1/QUALIFICATION').rglob('*') if p.is_file()]
elif stage=='preparation_code':
    check_guard('E650_INDEPENDENT_FILTER_QUALIFICATION_AUDIT');assert load('results/E650/v1/QUALIFICATION/independent_qualification_audit.json')['all_complete']
    paths=['tools/prepare_E650_word_controls.py','tools/verify_E650_input.py','tools/run_E650_word_controls.py','tools/verify_E650_controls.py','results/E650/v1/QUALIFICATION/independent_qualification_audit.json']
elif stage=='input':
    verify_bindings(load('data/metadata/E650_preparation_code_freeze.json')['bindings']);check_guard('E650_WORD_CONTROL_INPUT_PREPARATION')
    paths=[p.as_posix() for par in ['INPUT','TRUTH_ONLY'] for p in Path('results/E650/v1',par).rglob('*') if p.is_file()]
elif stage=='input_audit':
    check_guard('E650_INDEPENDENT_WORD_CONTROL_INPUT_AUDIT');assert load('results/E650/v1/INPUT_AUDIT/independent_input_audit.json')['all_complete']
    paths=['results/E650/v1/INPUT_AUDIT/independent_input_audit.json']
elif stage=='control_output':
    for n in ['preparation_code','input','input_audit']:verify_bindings(load('data/metadata/E650_'+n+'_freeze.json')['bindings'])
    check_guard('E650_WORD_INFORMATION_CONTROLS')
    paths=[p.as_posix() for p in Path('results/E650/v1/CONTROLS').rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E650_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),stage=stage,bindings={x:sha(x) for x in paths}))
