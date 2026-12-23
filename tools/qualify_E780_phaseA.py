from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys,copy,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E780_phaseA_contract import validate
from tools.audit_E780_phaseA import independent_plan
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
reg=json.loads((R/'data/metadata/E780_preregistration.json').read_text())
for p,h in reg['bindings'].items():assert sha(p)==h,p
pointer=dict(click=[dict(ref_id='FAKE_FORM',id=1)],response_length='long')
root=dict(kind='candidate',args=reg['phase_A_initial_arguments'],identity_admitted=True,parameters_documented=False,actual_API_query=False,links=[dict(args=pointer,documentation_link=True,data_request=False)])
child=dict(kind='documentation',args=pointer,parent_call_index=0,link_index=0,identity_admitted=True,parameters_documented=True,actual_API_query=False,links=[])
valid=[root,child];assert validate(valid,reg['phase_A_initial_arguments']) and independent_plan(valid,reg['phase_A_initial_arguments'])
bad=[valid[1:],valid+[child,child],[dict(root,actual_API_query=True),child],[dict(root,identity_admitted=False),child],[dict(root,parameters_documented=True),child],[root,dict(child,link_index=1)],[root,dict(child,parent_call_index=1)]]
for p in bad:
    try:validate(p,reg['phase_A_initial_arguments'])
    except ValueError:pass
    else:raise AssertionError('Bad preparation call accepted')
    assert not independent_plan(p,reg['phase_A_initial_arguments'])
paths=['tools/E780_phaseA_contract.py','tools/audit_E780_phaseA.py','tools/qualify_E780_phaseA.py','tools/freeze_E780_phaseA_code.py','tools/prepare_E780_phaseA.py','tools/freeze_E780_phaseA_evidence.py']
for p in paths:ast.parse((R/p).read_text(),filename=p)
out=R/'results/E780/v1';out.mkdir(parents=True,exist_ok=False)
v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',before_preparation=True,valid_plan=valid,invalid_plans=bad,source_free_invalid_plans=7,bindings={p:sha(p) for p in paths})
with (out/'phaseA_qualification.json').open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
print('E780preparation7adversarialbudget/parent/data-request casesPASS; no source or data requests')
