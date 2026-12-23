from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E932_io as io
from tools.E932_audit import assess
from tools.E918_controller import pack
def run(case_path,out,dest,mode='actual',fault_role='',fault_kind=''):
 if mode=='actual':io.permit();assert case_path=='data/metadata/E932_actual_case.json'and out==io.BASE+'/run'and dest==io.BASE+'/independent_audit.json'and not fault_role and not fault_kind
 else:assert mode=='qualification'and all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [case_path,out,dest])
 case=io.read(case_path);case_h=io.sha(case_path);io.local(out).mkdir(exist_ok=False);actors=[];values=[]
 for role in ['A','B']:
  target=out+'/'+role+'.json';stem=out+'/'+role;timeout=20
  command=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E932_worker.py',role,case_path,case_h,target,mode]
  if role==fault_role:
   assert mode=='qualification'and fault_kind in ['failure','missing','deadline'];command=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E932_control_worker.py',fault_kind];timeout=.1 if fault_kind=='deadline'else 20
  t=io.owned(command,stem,timeout);io.write(stem+'_terminal.json',t);actors.append(dict(role=role,terminal=stem+'_terminal.json',result=target))
  if t['returncode']or t['timeout']or not t['child_ended']or not io.local(target).exists():break
  value=io.read(target);assert value['role']==role and value['case_SHA256']==case_h and value['pid']==t['child_pid']and value['parent_pid']==t['parent_pid'];values.append(value)
 if len(values)!=2:decision=dict(P0='PARTIAL_REQUIRED_SOURCE_ACTOR',P1='UNASSESSED',prediction_pass=None,analysis=None)
 else:decision=assess(case,values)
 bindings={case_path:case_h};bindings.update({p:io.sha(p)for p in case['metadata_paths'].values()})
 if mode=='actual':bindings.update(io.read(io.FREEZE)['bindings']);bindings[io.FREEZE]=io.sha(io.FREEZE);bindings[io.BASE+'/launch_permit.json']=io.sha(io.BASE+'/launch_permit.json')
 # A fresh checksum binds the current entity; no image/header decoding in controller.
 entity_exists=io.local(case['entity_path']).is_file()
 if entity_exists and len(values)==2 and decision['P0']=='PASS_SCOPED_PROVENANCE'and all(v['status']=='COMPLETE'and v['entity']and v['entity']['available']for v in values):
  if io.local(case['entity_path']).stat().st_size>4*2**20:decision=dict(P0='NOT_READY_TECHNICAL_GATE',P1='ENTITY_CAP',prediction_pass=None,analysis=None)
  else:
   current=io.sha(case['entity_path']);bindings[case['entity_path']]=current
   if len(values)==2 and any(v['entity']and v['entity']['available']and v['entity']['SHA256']!=current for v in values):decision=dict(P0='NOT_READY_TECHNICAL_GATE',P1='ENTITY_CHANGED',prediction_pass=None,analysis=None)
 assert io.sha(case_path)==case_h
 for key,path in case['metadata_paths'].items():assert io.sha(path)==case['metadata_SHA256'][key]
 for p in io.local(out).iterdir():
  if p.is_file():bindings[p.relative_to(R).as_posix()]=io.sha(p.relative_to(R))
 value=pack([('utc',io.now()),('P0',decision['P0']),('P1',decision['P1']),('prediction_pass',decision['prediction_pass']),('analysis',decision['analysis']),('actors',actors),('bindings',bindings),('entity_exists_at_final',entity_exists),('encoded_entity',values[0]['entity']if len(values)==2 and values[0]['entity']==values[1]['entity']else None),('all_owned_children_ended',all(io.read(x['terminal'])['child_ended']for x in actors)),('no_pixel_or_entropy_decode_or_view',True),('limitations',dict(nominal_metadata_not_physical_foliation_or_boundary=True,known_development_exposure_not_independent_confirmation=True,Python_hook_not_OS_isolation=True,startup_stdlib_and_own_config_before_hook_not_observed=True))])
 io.write(dest,value);assert io.read(dest)==value;return value
if __name__=='__main__':
 if len(sys.argv)==1:run('data/metadata/E932_actual_case.json',io.BASE+'/run',io.BASE+'/independent_audit.json');print('E932 original metadata/encoded-source final retained; no image decoded or displayed.')
 else:run(*sys.argv[1:]);print('E932 source-free full final-driver entry retained.')
