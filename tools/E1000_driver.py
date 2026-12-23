from pathlib import Path
import sys,subprocess,os,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1000_io as io
def run(config,out,owned=False):
 assert io.local(out).is_relative_to(io.local(io.BASE));c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.permit();assert config==io.BASE+'/actual_config.json'and out==io.BASE+'/run'
 folder=io.local(out);folder.mkdir(parents=True,exist_ok=False);actors=[]
 for role in ['A','B']:
  dest=out+'/'+role+'.json';started=io.now();timeout=False
  with (folder/(role+'.stdout')).open('xb')as stdout,(folder/(role+'.stderr')).open('xb')as stderr:
   p=subprocess.Popen([sys.executable,'-B','-X','utf8',str(R/'tools/E1000_worker.py'),role,config,dest],cwd=R,stdout=stdout,stderr=stderr)
   try:code=p.wait(timeout=0.15 if owned and c.get('faults',{}).get(role)=='deadline'else 10)
   except subprocess.TimeoutExpired:p.kill();code=p.wait();timeout=True
  term=dict(parent_pid=os.getpid(),child_pid=p.pid,started_utc=started,finished_utc=io.now(),returncode=code,timeout=timeout,child_ended=True)
  io.write(out+'/'+role+'_terminal.json',term);actors.append(dict(role=role,result=dest,terminal=out+'/'+role+'_terminal.json',success=code==0 and not timeout and io.local(dest).is_file()and io.local(dest).stat().st_size<=4096))
 success=all(a['success']for a in actors);equal=None;projection=None
 if success:
  left,right=[io.local(a['result']).read_bytes()for a in actors];equal=left==right
  if equal:projection=io.read(actors[0]['result'])
 result=dict(utc=io.now(),P0='PASS_SCOPED_PROVENANCE'if success else'PARTIAL_REQUIRED_METADATA_ACTOR',P1='PRE_SELECTION_FAILURE_IDENTIFIED'if projection is not None and projection['prediction_pass']else'NO_CHECKED_PRE_SELECTION_EXPLANATION'if projection is not None else'UNASSESSED_METADATA_DISAGREEMENT'if success else'UNASSESSED_REQUIRED_ACTOR',prediction_pass=projection['prediction_pass']if projection is not None else None,projection=projection,complete_metadata_bytes_identical=equal,actors=actors,all_owned_children_ended=True,no_network_URI_scan_or_source_prose_display=True,bindings={p:io.sha(p)for p in [config,c['raw'],c['original']]+[a[k]for a in actors for k in ['result','terminal']if io.local(a[k]).is_file()]})
 return result
if __name__=='__main__':
 result=run(io.BASE+'/actual_config.json',io.BASE+'/run');io.write(io.BASE+'/independent_audit.json',result);print('E1000 actual metadata controller finished; no source text displayed.')
