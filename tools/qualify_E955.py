from pathlib import Path
import sys,copy,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E955_io as io
from tools.E955_A import evaluate as A
from tools.E955_B import evaluate as B
from tools.E955_driver import run
from tools.E844_io import owned,WORKER,decode
from tools.E918_controller import pack
root=io.BASE+'/qualification/v1';io.local(root).mkdir(parents=True,exist_ok=False)
reg=io.read(io.REG);original=io.read('data/metadata/E955_lineage_ledger.json');cases=io.read('data/metadata/E955_owned_cases_plan.json')
base=dict(ledger_path='data/metadata/E955_lineage_ledger.json',cases_path='data/metadata/E955_owned_cases_plan.json',legacy_code_bindings={p:io.sha(p)for p in reg['legacy_scientific_code_files']})
trials=[]
def variant(name,ledger=None,plan=None,config=None,ready=True,pred=True,stage='CURRENT_CODE_LINEAGE_ONLY'):
 cfg=copy.deepcopy(base)if config is None else config
 if ledger is not None:p=root+'/'+name+'_ledger.json';io.write(p,ledger);cfg['ledger_path']=p
 if plan is not None:p=root+'/'+name+'_cases.json';io.write(p,plan);cfg['cases_path']=p
 src=root+'/'+name+'_config.json';io.write(src,cfg);answers=[]
 for fn in [A,B]:
  try:value=fn(cfg)
  except(ValueError,TypeError,KeyError,UnicodeError,FileNotFoundError):value=None
  assert(value is not None)==ready,name
  if ready:assert value['prediction_pass']is pred and value['P1']==stage,name
  answers.append(value)
 assert answers[0]==answers[1],name
 trials.append(dict(name=name,ready=ready,prediction=pred if ready else None,config=src,result_SHA256=hashlib.sha256(json.dumps(answers[0],sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()).hexdigest()));return src,answers[0]
positive,value=variant('positive');assert value['owned_case_count']==len(cases['cases'])and len(value['ledger_entry_ids'])==22 and value['physical_boundary_readiness_established']is False
negative=copy.deepcopy(original);gone=negative['entries'].pop();negative['unavailable_link_ids']=[gone['id']]
negative_src,_=variant('negative_declared_link_unavailable',ledger=negative,pred=False,stage='CURRENT_CODE_LINEAGE_INCOMPLETE')
unassessed=copy.deepcopy(original);unassessed['assessment']='UNASSESSED';unassessed_src,_=variant('unassessed',ledger=unassessed,pred=None,stage='UNASSESSED_CODE_LINEAGE')
for name,mut in [('bad_span',lambda e:e['entries'][0].update(start_byte=True)),('bad_source_hash',lambda e:e['entries'][0].update(path_SHA256='0'*64)),('bad_literal',lambda e:e['entries'][0].update(literal_UTF8='OWNED_WRONG_LITERAL')),('wrong_field',lambda e:e['entries'][0].update(id='unknown_field')),('wrong_confidence',lambda e:e['entries'][0].update(confidence='SEMANTIC_CERTAINTY')),('wrong_scope',lambda e:e.update(scope='HISTORICAL_EXECUTION_VERIFIED')),('historical_claim',lambda e:e.update(historical_execution_equivalence='VERIFIED')),('physical_claim',lambda e:e.update(physical_boundary_readiness='VERIFIED')),('undeclared_missing_link',lambda e:e['entries'].pop()),('extra_ledger_key',lambda e:e.update(extra=True)),('wrong_entry_path',lambda e:e['entries'][0].update(path='src/corpus/OWNED_NOT_A_SOURCE.py'))]:
 e=copy.deepcopy(original);mut(e);variant(name,ledger=e,ready=False)
for name,mut in [('extra_plan_key',lambda e:e.update(extra=True)),('Boolean_expected_flag',lambda e:e['cases'][0]['expected_rows'][0].update(paragraph_start=0)),('bad_input_hash',lambda e:e['cases'][0].update(input_SHA256='0'*64)),('Boolean_input_bytes',lambda e:e['cases'][0].update(input_bytes=True)),('out_of_scope_owned_case_path',lambda e:e['cases'][0].update(input_path=root+'/OWNED_NOT_A_SOURCE.bin')),('wrong_owned_expected_text',lambda e:e['cases'][0]['expected_rows'][0].update(text_without_comments='OWNED_WRONG_EXPECTATION'))]:
 e=copy.deepcopy(cases);mut(e);variant(name,plan=e,ready=False)
bad=copy.deepcopy(base);bad['legacy_code_bindings'][reg['legacy_scientific_code_files'][0]]='0'*64;variant('bad_config_code_hash',config=bad,ready=False)
bad=copy.deepcopy(base);bad['extra']=True;refusal_src,_=variant('extra_config_key',config=bad,ready=False)
fresh=[]
for name,source,stage,pred in [('positive',positive,'CURRENT_CODE_LINEAGE_ONLY',True),('negative',negative_src,'CURRENT_CODE_LINEAGE_INCOMPLETE',False),('unassessed',unassessed_src,'UNASSESSED_CODE_LINEAGE',None),('refusal',refusal_src,'NOT_READY_CODE_CONTRACT',None)]:
 dest=root+'/'+name+'_final.json';out=root+'/'+name+'_run';stem=root+'/'+name+'_driver'
 t=owned([WORKER,'-I','-S','-B','-X','utf8','tools/E955_driver.py',source,out,dest],stem,60);io.write(stem+'_terminal.json',t);assert t['returncode']==0 and t['child_ended']and not t['timeout']
 a=io.read(dest);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']==stage and a['prediction_pass']is pred and a['all_owned_children_ended']
 fresh.append(dict(name=name,source=source,final=dest))
partials=[]
for role in ['producer','reference']:
 for name,code,limit in [('failure','raise SystemExit(7)',5),('missing','pass',5),('deadline','import time;time.sleep(5)',.1)]:
  label=role+'_'+name
  def inject(command,stem,timeout):return owned([WORKER,'-I','-S','-B','-c',code],stem,limit)if command[7]==role else owned(command,stem,timeout)
  dest=root+'/partial_'+label+'_final.json';a=run(positive,root+'/partial_'+label+'_run',dest,synthetic=True,owner=inject)
  assert a['P0']=='PARTIAL_REQUIRED_RETENTION_ACTOR'and a['prediction_pass']is None and len(a['actors'])==(1 if role=='producer'else 2)and a['all_owned_children_ended'];partials.append(label)
t=owned([WORKER,'-I','-S','-B','-c','print(1)'],root+'/standalone_success',5);io.write(root+'/standalone_success_terminal.json',t);assert t['returncode']==0 and t['child_ended']and not t['timeout']
t=owned([WORKER,'-I','-S','-B','-X','utf8','tools/E955_access_probe.py'],root+'/access_probe',20);io.write(root+'/access_probe_terminal.json',t);assert t['returncode']==0 and t['child_ended']and not t['timeout'];probe=io.read(io.BASE+'/qualification/access_probe.json');assert probe['status']=='PASS'and probe['no_actual_native_path_addressed']and len(probe['file_access']['denied'])==2
strict=[]
for name,data in [('duplicate',b'{"x":1,"x":2}'),('nonfinite',b'{"x":NaN}'),('surrogate',b'{"x":"\\ud800"}'),('badUTF8',b'\xff')]:
 try:decode(data)
 except(ValueError,UnicodeError):strict.append(name)
 else:raise AssertionError(name)
try:pack([('owned',1),('owned',2)])
except ValueError:pass
else:raise AssertionError('duplicate final key not refused')
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',sourcefree_owned_only=True,no_native_or_protected_body=True,direct_A_B_contract_trials=trials,owned_parser_expected_cases=len(cases['cases']),fresh_full_driver_entries=fresh,real_partial_controls_BOTH_positions=partials,standalone_success=True,access_canary_and_Popen_Python_audit_controls=True,strict_JSON_refusals=strict,duplicate_final_key_refusal=True,all_owned_children_ended=True,synthetic_partial_outputs_not_original_scientific_P0_partials=True))
print('E955 source-free ledger/parser/fullfinal/both-position failure/access/strictJSON qualification PASS.')
