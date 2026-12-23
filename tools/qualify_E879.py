from pathlib import Path
import sys,json,copy,time,hashlib,types
from unittest.mock import patch
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E879_io as io,E879_producer as p,E879_reference as q
from tools.run_E879 import pipeline
from tools.E879_verify import check
from tools.E879_reader import text
OUT=io.BASE+'/qualification';io.local(OUT).mkdir(parents=True);cases=[]
def fixture(folder):
 io.local(folder).mkdir();site=io.local(folder+'/software');site.mkdir();names=['SYNTHETIC/a.bin','SYNTHETIC/b.bin','SYNTHETIC/c.bin'];bodies=[b'abc',b'defg',b'hijkl']
 for name,body in zip(names,bodies):dest=site/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.open('xb').write(body)
 return dict(profile=dict(allowed_payload_root=str(site),direct_site=str(site)),exact_source_paths=[(site/n).as_posix() for n in names],exact_relative_paths=names,exact_file_count=3,first_relative_components=['SYNTHETIC'],raw_snapshot_root=folder+'/raw',per_file_cap=100,aggregate_source_cap=300)
d=fixture(OUT+'/good');a=p.snapshot(d,R);b=q.snapshot(d,R);assert a['ready'] and b['ready'] and a['rows']==b['rows'] and a['source_bytes']==b['source_bytes']==12 and a['rows'][0]['SHA256']=='ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad';assert [io.local(r['raw_copy_path']).read_bytes() for r in a['rows']]==[b'abc',b'defg',b'hijkl'];cases.append('hand_3files_12bytes_exact_rawcopies_independent_source_hashes')
for variant in ['per_file_cap','aggregate_cap','wrong_exact_literal','forbidden_component','traversal','duplicate_paths','outside_rawroot']:
 d=fixture(OUT+'/'+variant)
 if variant=='per_file_cap':d['per_file_cap']=2
 elif variant=='aggregate_cap':d['aggregate_source_cap']=3
 elif variant=='wrong_exact_literal':d['exact_source_paths'][0]=d['exact_source_paths'][0]+'WRONG'
 elif variant=='forbidden_component':d['first_relative_components']=['UNADMITTED']
 elif variant=='traversal':d['exact_relative_paths'][0]='SYNTHETIC/../a.bin'
 elif variant=='duplicate_paths':d['exact_source_paths'][1]=d['exact_source_paths'][0]
 elif variant=='outside_rawroot':d['raw_snapshot_root']=str(R.parent/'SYNTHETIC_NEVER_CREATED_E879')
 a=p.snapshot(d,R);b=q.snapshot(d,R);assert not a['ready'] and not b['ready']
 if variant in ['per_file_cap','wrong_exact_literal','forbidden_component','traversal']:
  assert a['attempt_ledger'] and a['attempt_ledger'][-1]['source_opened']is False and a['attempt_ledger'][-1]['source_bytes_read']==0
 if variant=='aggregate_cap':assert len(a['rows'])==len(b['rows'])==1 and a['attempt_ledger'][-1]['source_bytes_read']==b['attempt_ledger'][-1]['source_bytes_read']==0
 cases.append(variant+'_refused_without_rescue')
for variant in ['copy_corrupt','copy_missing','source_changed_between_passes']:
 d=fixture(OUT+'/'+variant);a=p.snapshot(d,R);assert a['ready'];path=io.local(a['rows'][0]['raw_copy_path']) if variant!='source_changed_between_passes' else Path(d['exact_source_paths'][0]);original=path.read_bytes();preserved=io.local(OUT+'/'+variant+'/preserved_original_bytes.bin');preserved.open('xb').write(original)
 if variant=='copy_missing':path.rename(io.local(OUT+'/'+variant+'/preserved_original_copy.bin'))
 else:path.write_bytes(original[:-1]+bytes([original[-1]^1]))
 b=q.snapshot(d,R);assert not b['ready'] and b['attempt_ledger'][0]['source_bytes_read']==3;cases.append(variant+'_reference_detected_preserved_original')
for module,count in [(p,3),(q,4)]:
 d=fixture(OUT+'/mtime_'+module.__name__.split('.')[-1]);source=Path(d['exact_source_paths'][0]);original_stat=Path.stat;counter=[0]
 if module is q:assert p.snapshot(d,R)['ready']
 def changing_stat(self,*args,**kwargs):
  value=original_stat(self,*args,**kwargs)
  if self==source:
   counter[0]+=1
   if counter[0]==count:return types.SimpleNamespace(st_size=value.st_size,st_mtime_ns=value.st_mtime_ns+1)
  return value
 with patch.object(Path,'stat',changing_stat):value=module.snapshot(d,R)
 assert not value['ready'] and value['attempt_ledger'][0]['source_bytes_read']==3,(module.__name__,counter,value);cases.append(module.__name__+'_changed_during_read_mtime_refused')
for module in [p,q]:
 d=fixture(OUT+'/walk_refusal_'+module.__name__.split('.')[-1])
 if module is q:assert p.snapshot(d,R)['ready']
 with patch.object(module,'record_path',side_effect=ValueError('SYNTHETIC_REPARSE_OR_BOUNDARY_REFUSAL')):value=module.snapshot(d,R)
 assert not value['ready'] and value['attempt_ledger'][-1]['source_opened']is False and value['attempt_ledger'][-1]['source_bytes_read']==0;cases.append(module.__name__+'_walk_refusal_before_body_open')
for wrong in [False,True]:
 folder=OUT+('/paired_wrong' if wrong else '/paired_good');d=fixture(folder);source=folder+'/input.json';io.write(source,dict(data=d,wrong_producer=wrong));assert pipeline(folder+'/run',source);a=check(folder+'/run',source);assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['prediction_complete_52_current_identities_and_copies_agree']==(not wrong);cases.append('actual_owned_synthetic_pair_'+str(wrong))
 if not wrong:good=a
s=text(good);assert s.isascii() and len(s)<14000;cases.append('summary_bound')
v=copy.deepcopy(good);v['original_records'][0]['value']['diagnostic']={'SYNTHETIC':'X'*15000}
try:text(v)
except ValueError:cases.append('summary_cap_refuses')
else:raise AssertionError('summarycap')
stages=[]
for variant in ['failed_worker','missing_result','timeout','deadline','corrupt_receipt']:
 folder=OUT+'/stage_'+variant;d=fixture(folder);source=folder+'/input.json';io.write(source,dict(data=d))
 def owner(cmd,stem,timeout):
  producer='producer'in cmd
  if producer and variant=='failed_worker':io.write(stem+'.json',dict(SYNTHETIC_COLLISION=True))
  result=io.owned(cmd,stem,.000001 if producer and variant=='timeout' else timeout)
  if producer and variant=='missing_result' and result['returncode']==0:io.local(stem+'.json').rename(io.local(folder+'/preserved_original_result.json'))
  return result
 ticks=iter([0,181,182]) if variant=='deadline' else None;complete=pipeline(folder+'/run',source,owner,clock=(lambda:next(ticks)) if ticks else time.monotonic)
 if variant=='corrupt_receipt':
  path=folder+'/run/reference.json';r=io.read(path);io.local(path).rename(io.local(folder+'/preserved_original_reference.json'));r['source_SHA256']='0'*64;io.write(path,r)
  try:check(folder+'/run',source)
  except AssertionError:stages.append(dict(variant=variant,rejected=True))
  else:raise AssertionError(variant)
 else:assert not complete and check(folder+'/run',source)['P0']=='PARTIAL_REQUIRED_STAGE_OR_DEADLINE';stages.append(dict(variant=variant,P0='PARTIAL_REQUIRED_STAGE_OR_DEADLINE'))
assert not io.local(io.BASE+'/run').exists() and not io.local('data/raw/local_software/E879').exists() and not (R/'cache/E879').exists() and not any(m in sys.modules for m in ['torch','torchvision','open_clip','timm','numpy','PIL','ftfy','safetensors','pydantic','pydantic_core'])
old=io.read('results/E865/v1/qualification.json');batch=io.read('results/E865/v1/qualification_batch.json');walks=io.read('results/E874/v1/qualification_walks.json');assert old['status']==batch['status']==walks['status']=='PASS' and len(old['actual_reader_cases'])==5 and len(old['real_owned_process_controls'])==3 and len(batch['release_gate_cases'])==10
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,staged_failures=stages,reused_E865_reader5_process3_gate10_and_E874_walks_not_fresh=True,reused_bindings={p:io.sha(p) for p in ['results/E865/v1/qualification.json','results/E865/v1/qualification_batch.json','results/E874/v1/qualification_walks.json']},all_actual_fixture_payloads_and_copies_inside_project=True,no_actual_52source_payloads_or_target_imports=True,all_owned_children_ended=True));print(json.dumps(dict(status='PASS',cases=len(cases),staged_failures=len(stages))))
