from pathlib import Path
import sys
from datetime import datetime,timezone
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
stage=sys.argv[1];extra={};verify_bindings(load('data/metadata/E648_code_freeze.json')['bindings'])
if stage=='budget_v2':
    verify_bindings(load('data/metadata/E648_budget_amendment_v2.json')['bindings']);verify_bindings(load('data/metadata/E648_fixture_receipt_amendment_v2b.json')['bindings']);paths=['src/statistics/proof_guided_length_search_v2.py','tests/test_proof_guided_length_search_v2.py','tests/test_E648_budget_boundary_v2.py']+[p.as_posix() for p in Path('tools').glob('*E648*v2*.py')];extra=dict(fixtures=70,test_modules=load('data/metadata/E648_code_freeze.json')['test_modules']+['tests.test_proof_guided_length_search_v2','tests.test_E648_budget_boundary_v2'])
elif stage=='qualification_output_v2':
    check_guard('E648_LOOP_QUALIFICATION_V2');verify_bindings(load('data/metadata/E648_budget_v2_freeze.json')['bindings']);paths=[p.as_posix() for p in Path('results/E648/v1/QUALIFICATION_V2').rglob('*') if p.is_file()]
elif stage=='control_method_v2':
    check_guard('E648_INDEPENDENT_LOOP_QUALIFICATION_AUDIT_V2');check_guard('E648_INDEPENDENT_CONTROL_INPUT_AUDIT');check_guard('E648_PRECONTROL_CLOCK_BOUNDARY_STRESS_V2');assert load('results/E648/v1/CLOCK_STRESS_V2/summary.json')['status']=='PASS';assert load('results/E648/v1/QUALIFICATION_V2/independent_loop_audit.json')['all_complete'];verify_bindings(load('data/metadata/E648_input_freeze.json')['bindings']);paths=['tools/run_E648_blind_controls_v2.py','tools/verify_E648_controls_v2.py','results/E648/v1/QUALIFICATION_V2/independent_loop_audit.json','results/E648/v1/CLOCK_STRESS_V2/summary.json','results/E648/v1/INPUT/independent_input_audit.json']
elif stage=='control_output_v2':
    check_guard('E648_BLIND_LENGTH_LEARNING_CONTROLS_V2');verify_bindings(load('data/metadata/E648_control_method_v2_freeze.json')['bindings']);paths=[p.as_posix() for p in Path('results/E648/v1/CONTROLS_V2').rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E648_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),stage=stage,bindings={x:sha(x) for x in paths},**extra))
