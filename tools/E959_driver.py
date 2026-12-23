from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E959_io as io
from tools.E959_audit import audit
from tools.E918_controller import pack
def run(source,out,dest,mode='actual',fault_role='',fault_kind=''):
 if mode=='actual':io.permit();assert source=='data/metadata/E959_main_spec.json'and out==io.BASE+'/run'and dest==io.BASE+'/independent_audit.json'and not fault_role
 else:assert mode=='qualification'and all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [source,out,dest])
 before=io.sha(source);io.local(out).mkdir(exist_ok=False);actors=[];values=[];analysis=None
 for role in ['A','B']:
  target=out+'/'+role+'.json';stem=out+'/'+role;limit=60;cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E959_worker.py',role,source,target,mode]
  if role==fault_role or fault_role=='BOTH':
   assert mode=='qualification'and fault_kind in ['failure','missing','deadline','caught_exception']
   if fault_kind=='caught_exception':cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E959_fixture_exception_worker.py',role,source,target]
   else:cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E959_control_worker.py',fault_kind];limit=.1 if fault_kind=='deadline'else 20
  t=io.owned(cmd,stem,limit);io.write(stem+'_terminal.json',t);actors.append(dict(role=role,result=target,terminal=stem+'_terminal.json'));assert t['child_ended']
  for label in ['stdout','stderr']:
   z=t[label+'_raw'];assert io.sha(z['path'])==z['sha256']and io.local(z['path']).stat().st_size==z['bytes']
  if t['returncode']or t['timeout']or not io.local(target).exists():break
  v=io.read(target);assert v['role']==role and v['pid']==t['child_pid']and v['parent_pid']==t['parent_pid']and v['source_SHA256']==before;values.append(v)
 P0='PASS_SCOPED_PROVENANCE';P1='UNASSESSED';pred=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_TERMINAL_ROLE_ACTOR'
 elif values[0]['status']!=values[1]['status']:P0='NOT_READY_ACTOR_DISAGREEMENT'
 elif values[0]['status']in ['REFUSED','EXCEPTION']:P1='NOT_READY_CONTRACT';analysis=dict(actor_reported_exception=values[0]['status']=='EXCEPTION')
 else:
  try:analysis=audit(io.read(source),values[0]['result'],values[1]['result'])
  except(ValueError,TypeError,KeyError,IndexError)as e:P0='NOT_READY_CERTIFICATE_OR_ACTOR_DISAGREEMENT';analysis=dict(error_type=type(e).__name__,reason=str(e))
  else:pred=analysis['prediction_pass'];P1='EXACT_TERMINAL_ROLE_RANGES_VERIFIED'if pred else'EXACT_TERMINAL_ROLE_RANGES_CONTRADICTED'
 assert io.sha(source)==before;bindings={source:before}
 if mode=='actual':bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({p:io.sha(p)for p in [io.FREEZE,io.BASE+'/launch_permit.json']})
 bindings.update({p.relative_to(R).as_posix():io.sha(p.relative_to(R))for p in io.local(out).iterdir()if p.is_file()})
 v=pack([('utc',io.now()),('P0',P0),('P1',P1),('prediction_pass',pred),('analysis',analysis),('actors',actors),('bindings',bindings),('all_owned_children_ended',all(io.read(x['terminal'])['child_ended']for x in actors)),('source_free',True),('independence_limit','Separate DP/enumeration algorithms/processes; shared agent/runtime/hash/OS; no independent physical or historical truth.')]);io.write(dest,v);assert io.read(dest)==v;return v
if __name__=='__main__':
 source,out,dest,mode,*fault=sys.argv[1:];run(source,out,dest,mode,*fault);print('E959 bounded mathematical final ended; no source or native input.')
