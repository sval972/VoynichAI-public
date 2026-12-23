from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E932_io as io
from tools.E932_owned_fixtures import make
from tools.E932_outer import drive
io.guard('OP_E932_qualification_v1');assert io.read(io.BASE+'/qualification.json')['status']=='PASS'
root=io.BASE+'/qualification/full_controls';io.local(root).mkdir(exist_ok=False);refusals=[]
for name,raw in [('duplicate',b'{"x":1,"x":2}'),('nonfinite',b'{"x":NaN}'),('surrogate',b'{"x":"\\ud800"}'),('invalidUTF8',bytes([255]))]:
 source,case,data=make(root,name);path=case['metadata_paths']['notice'];io.local(path).write_bytes(raw);case['metadata_SHA256']['notice']=io.sha(path);io.local(source).write_text(__import__('json').dumps(case,indent=2),encoding='utf8')
 out=root+'/'+name+'/run';dest=root+'/'+name+'/final.json';t=drive([io.WORKER,'-I','-S','-B','-X','utf8','tools/E932_final_driver.py',source,out,dest,'qualification','',''],root+'/'+name+'/controller')
 assert t['returncode']==0 and t['child_ended']and not t['timeout'];a=io.read(dest);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']=='NOT_READY_CONTRACT'and a['prediction_pass']is None and a['all_owned_children_ended']
 for actor in a['actors']:
  r=io.read(actor['result']);assert r['entity']is None and not r['post_hook_denials']and not any(x['phase']=='ENCODED_ENTITY'for x in r['admitted_project_reads'])
 refusals.append(name)
corrupt=[]
for kind in ['disagreement','corrupt_read_trace']:
 source,case,data=make(root,kind);out=root+'/'+kind+'/run';dest=root+'/'+kind+'/final.json'
 t=drive([io.WORKER,'-I','-S','-B','-X','utf8','tools/E932_final_control.py',source,out,dest,kind],root+'/'+kind+'/controller');assert t['child_ended']and not t['timeout']
 if kind=='disagreement':
  assert t['returncode']==0;a=io.read(dest);assert a['P0']=='NOT_READY_TECHNICAL_GATE'and a['P1']=='ACTOR_DISAGREEMENT'and a['prediction_pass']is None and a['all_owned_children_ended']
 else:assert t['returncode']!=0 and not io.local(dest).exists()
 for role in ['A','B']:
  r=io.read(out+'/'+role+'_terminal.json');assert r['returncode']==0 and r['child_ended']and not r['timeout']
 corrupt.append(dict(kind=kind,controller_returncode=t['returncode'],final_exists=io.local(dest).exists(),owned_only_in_memory_assessor_input_corruption=True,original_actor_outputs_unchanged=True))
io.write(io.BASE+'/final_control_qualification.json',dict(utc=io.now(),status='PASS',fresh_full_final_contract_refusals=refusals,full_final_disagreement_and_corruption=corrupt,all_owned_children_ended=True,no_actual_entity_or_metadata_semantic_use=True,actual_final_driver_source_unchanged=True,deliberate_corruption_missing_final_not_original_P0_partial=True))
print('E932 full final contract-refusal/disagreement/corrupt-read-trace controls PASS; actual source still unopened.')
