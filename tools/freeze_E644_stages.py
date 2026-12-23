from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E644_preregistration.json');verify_bindings(p['bindings']);stage=sys.argv[1];extra={}
if stage=='preparation_code':
    paths=['src/statistics/control_complexity_ladder.py','tests/test_control_complexity_ladder.py']+[q.as_posix() for q in Path('tools').glob('*E644*.py')]
    extra=dict(fixtures=66,test_modules=['tests.test_control_complexity_ladder','tests.test_fixed_length_support','tests.test_query_key_enumeration','tests.test_word_pattern_support','tests.test_finite_support_table_decision','tests.test_finite_support_table_bitset_decision'])
elif stage=='input':
    verify_bindings(load('data/metadata/E644_preparation_code_freeze.json')['bindings']);check_guard('E644_SYNTHETIC_CONTROL_GENERATION');paths=[q.as_posix() for q in Path('results/E644/v1/INPUT').rglob('*') if q.is_file()]
elif stage=='blind_code':
    for n in ['preparation_code_freeze','input_freeze']:verify_bindings(load('data/metadata/E644_'+n+'.json')['bindings'])
    check_guard('E644_INDEPENDENT_CONTROL_INPUT_AUDIT');assert load('results/E644/v1/INPUT/independent_input_audit.json')['all_complete']
    paths=['tools/E644_calibration_harness.py','tools/run_E644_blind.py','tools/run_E644_assisted.py','tools/prepare_E644_oracle_lengths.py','tools/verify_E644_blind.py','results/E644/v1/INPUT/independent_input_audit.json']
elif stage in ['blind_output','assisted_output']:
    kind='BLIND' if stage=='blind_output' else 'ASSISTED';check_guard('E644_FRESH_BLIND_CALIBRATION' if kind=='BLIND' else 'E644_FRESH_LENGTH_ASSISTED_CALIBRATION');verify_bindings(load('data/metadata/E644_blind_code_freeze.json')['bindings']);paths=[q.as_posix() for q in (Path('results/E644/v1')/kind).rglob('*') if q.is_file()]
elif stage=='oracle_input':
    check_guard('E644_ORACLE_LENGTH_PACK_PREPARATION');verify_bindings(load('data/metadata/E644_blind_output_freeze.json')['bindings']);check_guard('E644_INDEPENDENT_BLIND_CALIBRATION_AUDIT');paths=[q.as_posix() for q in Path('results/E644/v1/ORACLE_INPUT').rglob('*') if q.is_file()]+['results/E644/v1/BLIND/independent_blind_audit.json']
elif stage=='final_audit_method':
    check_guard('E644_FRESH_LENGTH_ASSISTED_CALIBRATION');verify_bindings(load('data/metadata/E644_assisted_output_freeze.json')['bindings']);paths=['tools/verify_E644_assisted_and_compare.py','tools/E644_literal_calibration_audit.py']
else:raise ValueError('Unsupported stage')
target=Path('data/metadata/E644_'+stage+'_freeze.json');assert not target.exists();dump(target,dict(created_utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},stage=stage,before_dependent_stage=True,**extra))
