from pathlib import Path
import runpy,sys,json,ast
from tools.E269_control_spec import encode
p=Path('logs/E279_mask_audit_diagnostic.json');assert not p.exists()
try:runpy.run_path('tools/verify_E279_wildcard_qualification.py',run_name='__main__')
except AssertionError:
    t=sys.exc_info()[2]
    while t.tb_next:t=t.tb_next
    v=t.tb_frame.f_locals
    actual=v['actual'];expected=v['mm'];out=dict(failing_case=v['key'],stored_mask_counts=encode(actual),exhaustive_mask_mass_numerators=encode(dict(expected)),exact_probability=encode(v['q']),extra_stored_keys=encode({k:actual[k] for k in set(actual)-set(expected)}),missing_expected_keys=encode(list(set(expected)-set(actual))),all_extra_values_are_exact_zero=all(actual[k]==0 for k in set(actual)-set(expected)))
    p.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,indent=2))
else:raise RuntimeError('Original assertion did not reproduce')
