from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for p,h in read('data/metadata/E975_preregistration.json')['bindings'].items():assert sha(p)==h,p
names=['E971_io.py','E971_driver.py','E971_worker.py','E971_actual_driver_entry.py','build_E971_OP.py','final_E971.py','freeze_E971.py','issue_E971_launch_permit.py','close_E971.py','prepare_E971_stage_manifest_OP.py','qualify_E971_outer.py']
for name in names:
 s=(R/'tools'/name).read_bytes().decode().replace('\r\n','\n').replace('E971','E975')
 s=s.replace('COMPLETE_KEY_REUSE_COUNTEREXAMPLE','OWNED_STDLIB_NOREDIRECT_CONTROL_PASS').replace('COUNTEREXAMPLE_PREMISES_OR_CONTROLS_NOT_MET','OWNED_STDLIB_NOREDIRECT_CONTROL_NOT_ESTABLISHED')
 if name=='E971_io.py':s=s.replace("SOURCE='data/metadata/E975_problem.json'","SOURCE='data/metadata/E975_spec.json'")
 if name=='E971_driver.py':s=s.replace('owned_constructive_problem_not_native_or_human_search','owned_virtual_transport_not_source_network')
 if name=='E971_worker.py':s=s.replace('E975_counter_A','E975_redirect_A').replace('E975_counter_B','E975_redirect_B')
 if name=='freeze_E971.py':
  s=s.replace('OP_E975_registration_v2','OP_E975_registration_v1').replace('from tools import E975_io as io','from tools import E975_io as io\nimport urllib.request,urllib.error,urllib.response,email.message')
  needle='runtime={sys.executable,json.__file__,hashlib.__file__,re.__file__,datetime.__file__,string.__file__}';assert needle in s;s=s.replace(needle,needle+'|{urllib.request.__file__,urllib.error.__file__,urllib.response.__file__,email.message.__file__}')
 if name=='qualify_E971_outer.py':s=s.replace("('edge',True)","('narrow',False)")
 if name=='close_E971.py':
  s=s.replace('OP_E975_registration_v2','OP_E975_registration_v1').replace('E975_CONTEXT_KEY_NECESSITY_REPORT.md','E975_OWNED_REDIRECT_INTEGRATION_REPORT.md')
  needle="assert '270 closed scopes'in state and '## Latest E970'in state;state=state.replace('270 closed scopes','271 closed scopes',1).replace('## Latest E970','## Prior E970',1);at=state.index('## Prior E970')";assert needle in s;s=s.replace(needle,"assert '274 closed scopes'in state and '## Latest E974'in state;state=state.replace('274 closed scopes','275 closed scopes',1).replace('## Latest E974','## Prior E974',1);at=state.index('## Prior E974')")
  s=s.replace('271closed/21originalpartials','275closed/21originalpartials').replace('sourcefree_owned_constructive_DEVELOPMENT_problem','sourcefree_owned_virtual_transport_DEVELOPMENT').replace('no_public_native_example_in_constructed_problem','no_public_native_example_in_virtual_fixture').replace('context_supplied_as_known_constructed_truth_not_native_annotation','in_process_fake_transport_not_real_source_wire_trace').replace('owned context-key necessity countermodel','owned stdlib redirect integration').replace('Tests given-context logical implication only','Tests owned virtual dispatch only').replace('Source-free exact known-context/shared-key countermodel and three controls','Source-free stdlib redirect dispatch with deny/default-follow/canary controls')
 ast.parse(s);(R/'tools'/name.replace('E971','E975')).open('xb').write(s.encode())
old=(R/'tools/qualify_E971.py').read_bytes().decode().replace('E971','E975');tail=old[old.index('full=[]'):];tail=tail.replace("('edge',True)","('narrow',False)")
head='''from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E975_io as io
from tools.E975_redirect_A import inspect_problem as A
from tools.E975_redirect_B import inspect_problem as B
from tools.E975_qualification_helpers import problem,inputs,fresh
from tools.E975_driver import run
from tools.E918_controller import pack
root=io.BASE+'/qualification/core';io.local(root).mkdir(parents=True,exist_ok=False);cases=[]
def test(name,value,want=None,bad=False):
 out=[]
 for f in [A,B]:
  try:out.append(f(copy.deepcopy(value)))
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError):out.append(None)
 assert out[0]==out[1],name
 if bad:assert out[0]is None,name
 else:assert out[0]is not None and out[0]['prediction_pass']is want,name
 cases.append(dict(name=name,expected='REFUSED'if bad else want));return out[0]
p=test('full owned matrix',problem(),True);assert p['case_count']==p['passed_cases']==40
v=problem();v['variant']='allowing-canary';p=test('allowing canary rejected',v,False);assert p['case_count']==40 and p['passed_cases']==20
for name,field,value in [('narrow client','clients',['E973']),('narrow method','methods',['HEAD']),('narrow status','redirect_codes',[302]),('narrow policy','policies',['deny'])]:
 v=problem();v[field]=value;p=test(name,v,False);assert p['passed_cases']==p['case_count']and not p['full_registered_matrix']
for name,edit in [('missing root',lambda p:p.pop('methods')),('extra root',lambda p:p.update(extra=True)),('wrong version',lambda p:p.update(version='wrong')),('bad variant',lambda p:p.update(variant='unregistered')),('bool variant',lambda p:p.update(variant=True)),('empty clients',lambda p:p.update(clients=[])),('clients type',lambda p:p.update(clients=False)),('unknown client',lambda p:p.update(clients=['E967'])),('unknown module',lambda p:p.update(clients=['os'])),('duplicate clients',lambda p:p.update(clients=['E969','E969'])),('empty methods',lambda p:p.update(methods=[])),('POST',lambda p:p.update(methods=['POST'])),('bool method',lambda p:p.update(methods=[True])),('duplicate method',lambda p:p.update(methods=['GET','GET'])),('empty statuses',lambda p:p.update(redirect_codes=[])),('unsupported status',lambda p:p.update(redirect_codes=[304])),('float status',lambda p:p.update(redirect_codes=[302.0])),('bool status',lambda p:p.update(redirect_codes=[True])),('duplicate status',lambda p:p.update(redirect_codes=[302,302])),('empty policies',lambda p:p.update(policies=[])),('unknown policy',lambda p:p.update(policies=['allow'])),('duplicate policy',lambda p:p.update(policies=['deny','deny']))]:
 v=problem();edit(v);test(name,v,bad=True)
'''
s=head+tail;ast.parse(s);(R/'tools/qualify_E975.py').open('xb').write(s.encode());write('data/metadata/E975_code_preparation.json',dict(utc=now(),templates={p:sha(p)for p in ['tools/'+n for n in names]},separate_virtual_HTTPS_harnesses=True,source_modules_imported_only_whitelisted_class_not_acquire=True,real_network_not_part_of_fixture=True,no_actual_frozen_evaluation=True));print('E975 two independent virtual-transport harness framework and controls prepared, no real network.')
