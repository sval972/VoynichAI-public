from pathlib import Path
import sys,os,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1006_io as io
from tools.E1006_view import stage
def run(config,out,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.verify_source();assert config==io.BASE+'/actual_config.json'and out==io.BASE+'/run'
 io.local(out).mkdir(exist_ok=False);actors=[];values=[]
 for role in ['A','B']:
  dest=out+'/'+role+'.json';started=io.now();timeout=False
  with io.local(out+'/'+role+'.stdout').open('xb')as stdout,io.local(out+'/'+role+'.stderr').open('xb')as stderr:
   p=subprocess.Popen([sys.executable,'-B','-X','utf8',str(R/'tools/E1006_worker.py'),role,config,dest],cwd=R,stdout=stdout,stderr=stderr)
   try:code=p.wait(timeout=.2 if owned and c.get('faults',{}).get(role)=='deadline'else 20)
   except subprocess.TimeoutExpired:p.kill();code=p.wait();timeout=True
  terminal=dict(parent_pid=os.getpid(),child_pid=p.pid,started_utc=started,finished_utc=io.now(),returncode=code,timeout=timeout,child_ended=True);tp=out+'/'+role+'_terminal.json';io.write(tp,terminal);success=code==0 and not timeout and io.local(dest).is_file()and io.local(dest).stat().st_size<=65536;actors.append(dict(role=role,result=dest,terminal=tp,success=success))
  if success:
   v=io.read(dest);assert v['pid']==p.pid and v['parent_pid']==os.getpid()and v['role']==role;values.append(v)
 P0='PASS_SCOPED_PROVENANCE';p=None;equal=None;P1='NOT_READY_METADATA_CONTRACT'
 if len(values)!=2:P0='PARTIAL_REQUIRED_METADATA_ACTOR';P1='UNASSESSED'
 elif values[0]['status']!=values[1]['status']or values[0]['projection']!=values[1]['projection']:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 elif values[0]['status']=='COMPLETE':
  try:
   contents=[]
   for v in values:
    path=io.local(v['complete_metadata_path']);expected=(json.dumps(v['projection'],ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n').encode('ascii')
    if not path.is_file()or path.stat().st_size>49152 or io.sha(v['complete_metadata_path'])!=v['complete_metadata_SHA256']or path.read_bytes()!=expected:raise ValueError('full metadata bytes')
    if v['projection']['document']is not None:
     d=io.local(v['complete_metadata_path'].replace('_metadata.json','_decoded.bin'));raw=d.read_bytes();doc=v['projection']['document']
     if raw!=doc['UTF8_document'].encode('utf8')or len(raw)!=doc['decoded_bytes']or io.sha(d.relative_to(R))!=doc['decoded_SHA256']:raise ValueError('complete decoded bytes')
    contents.append(expected)
   if contents[0]!=contents[1]:raise ValueError('full metadata disagreement')
   equal=True;p=values[0]['projection'];P1=stage(p)
  except(ValueError,OSError,TypeError,KeyError):P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 if not owned:io.verify_source()
 paths=[config]+c['packets']+[p.relative_to(R).as_posix()for p in io.local(out).iterdir()if p.is_file()]
 for packet in c['packets']:paths.extend(p.relative_to(R).as_posix()for p in io.local(packet).parent.iterdir()if p.is_file())
 if not owned:paths.extend(p.relative_to(R).as_posix()for folder in [io.BASE+'/raw',io.BASE+'/source_run']for p in io.local(folder).rglob('*')if p.is_file())
 bindings={p:io.sha(p)for p in paths}
 if not owned:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({io.FREEZE:io.sha(io.FREEZE),io.BASE+'/launch_permit.json':io.sha(io.BASE+'/launch_permit.json')})
 return dict(utc=io.now(),P0=P0,P1=P1,prediction_pass=None if p is None else p['prediction_pass'],projection=p,complete_selected_metadata_bytes_identical=equal,actors=actors,bindings=bindings,all_owned_children_ended=True,no_data_code_README_tail_native_or_H012_admission=True)
if __name__=='__main__':
 a=run(io.BASE+'/actual_config.json',io.BASE+'/run');io.write(io.BASE+'/independent_audit.json',a);print('E1006 exact two-endpoint metadata audit ended; provider assertions only.')
