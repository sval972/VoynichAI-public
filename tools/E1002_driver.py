from pathlib import Path
import sys,subprocess,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1002_io as io
def run(config,out,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.permit();assert config==io.BASE+'/actual_config.json'and out==io.BASE+'/run'
 io.local(out).mkdir(exist_ok=False);actors=[];values=[]
 for role in ['A','B']:
  dest=out+'/'+role+'.json';started=io.now();timeout=False
  with io.local(out+'/'+role+'.stdout').open('xb')as stdout,io.local(out+'/'+role+'.stderr').open('xb')as stderr:
   p=subprocess.Popen([sys.executable,'-B','-X','utf8',str(R/'tools/E1002_worker.py'),role,config,dest],cwd=R,stdout=stdout,stderr=stderr)
   try:code=p.wait(timeout=.2 if owned and c.get('faults',{}).get(role)=='deadline'else 20)
   except subprocess.TimeoutExpired:p.kill();code=p.wait();timeout=True
  term=dict(parent_pid=os.getpid(),child_pid=p.pid,started_utc=started,finished_utc=io.now(),returncode=code,timeout=timeout,child_ended=True);tp=out+'/'+role+'_terminal.json';io.write(tp,term);success=code==0 and not timeout and io.local(dest).is_file()and io.local(dest).stat().st_size<=65536
  actors.append(dict(role=role,result=dest,terminal=tp,success=success))
  if success:
   v=io.read(dest);assert v['pid']==p.pid and v['parent_pid']==os.getpid()and v['role']==role;values.append(v)
 P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_DOCUMENT_CONTRACT';p=None;equal=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_METADATA_ACTOR';P1='UNASSESSED'
 elif values[0]['status']!=values[1]['status']or values[0]['projection']!=values[1]['projection']:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 elif values[0]['status']=='COMPLETE':
  p=values[0]['projection'];equal=True;P1='SOURCE_UNAVAILABLE_TECHNICAL'if p['explicit_tool_or_service_error']else'DOCUMENTARY_WINDOW_AVAILABLE'
 if not owned:io.verify()
 paths=[config,c['raw'],c['original']]+[p.relative_to(R).as_posix()for p in io.local(out).iterdir()if p.is_file()];bindings={p:io.sha(p)for p in paths}
 if not owned:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({io.FREEZE:io.sha(io.FREEZE),io.BASE+'/launch_permit.json':io.sha(io.BASE+'/launch_permit.json')})
 return dict(utc=io.now(),P0=P0,P1=P1,prediction_pass=None,projection=p,complete_window_and_metadata_identical=equal,actors=actors,bindings=bindings,all_owned_children_ended=True,semantic_assessment_not_yet_performed=True,no_dataset_native_or_H012_admission=True)
if __name__=='__main__':
 a=run(io.BASE+'/actual_config.json',io.BASE+'/run');io.write(io.BASE+'/independent_audit.json',a);print('E1002 mechanical documentary frame audit ended; source assertions not yet assessed.')
