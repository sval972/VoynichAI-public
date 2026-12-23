from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E955_io as io
from tools.E844_io import owned,WORKER
from tools.E918_controller import pack
def run(source,out,dest,synthetic=False,owner=owned):
 if synthetic:assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [source,out,dest])
 else:assert source==io.BASE+'/audit_config.json'and out==io.BASE+'/run'and dest==io.BASE+'/independent_audit.json';io.permit();assert owner is owned
 io.local(out).mkdir(exist_ok=False);before=io.sha(source);actors=[];frames=[]
 for role in ['producer','reference']:
  target=out+'/'+role+'.json';stem=out+'/'+role;cmd=[WORKER,'-I','-S','-B','-X','utf8','tools/E955_worker.py',role,source,target,'synthetic'if synthetic else'actual']
  t=owner(cmd,stem,20);tp=stem+'_terminal.json';io.write(tp,t);actors.append(dict(role=role,result=target,terminal=tp))
  assert t['child_ended']
  for label in ['stdout','stderr']:
   x=t[label+'_raw'];assert io.sha(x['path'])==x['sha256']and io.local(x['path']).stat().st_size==x['bytes']
  if t['returncode']or t['timeout']or not io.local(target).is_file():break
  v=io.read(target);assert v['role']==role and v['pid']==t['child_pid']and v['parent_pid']==t['parent_pid']and v['bindings'][source]==before and not v['file_access']['denied']
  for p,h in v['bindings'].items():assert io.sha(p)==h,p
  assert v['status']in ['COMPLETE','SOURCE_CONTRACT_REFUSAL'];frames.append(v)
 assert io.sha(source)==before
 if len(frames)!=2:P0='PARTIAL_REQUIRED_RETENTION_ACTOR';P1='UNASSESSED';pred=None;analysis=None
 elif frames[0]['status']!=frames[1]['status']or frames[0]['analysis']!=frames[1]['analysis']:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED';pred=None;analysis=None
 elif frames[0]['analysis']is None:P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_CODE_CONTRACT';pred=None;analysis=None
 else:P0='PASS_SCOPED_PROVENANCE';analysis=frames[0]['analysis'];P1=analysis['P1'];pred=analysis['prediction_pass']
 bindings={source:before}
 for v in frames:bindings.update(v['bindings'])
 bindings.update({p.relative_to(R).as_posix():io.sha(p.relative_to(R))for p in io.local(out).iterdir()if p.is_file()})
 if not synthetic:
  bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({p:io.sha(p)for p in [io.FREEZE,io.BASE+'/launch_permit.json',io.BASE+'/final_config.json']})
 value=pack([('utc',io.now()),('P0',P0),('P1',P1),('prediction_pass',pred),('analysis',analysis),('actors',actors),('bindings',bindings),('all_owned_children_ended',all(io.read(x['terminal'])['child_ended']for x in actors)),('same_agent_runtime_not_independent_historical_semantics',True),('no_native_or_protected_source_body_requested',True)])
 io.write(dest,value);assert io.read(dest)==value;return value
if __name__=='__main__':
 assert len(sys.argv)==4;run(*sys.argv[1:],synthetic=True)
