from pathlib import Path
import sys,os,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1007_io as io
from tools.E1007_view import stage
from tools.E991_ledger_io import equal_complete
def run(config,out,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.verify_source();assert config==io.BASE+'/actual_config.json'and out==io.BASE+'/run'and set(c)=={'packets'}
 io.local(out).mkdir(exist_ok=False);actors=[];values=[]
 for role in ['A','B']:
  dest=out+'/'+role+'.json';start=io.now();timeout=False
  with io.local(out+'/'+role+'.stdout').open('xb')as stdout,io.local(out+'/'+role+'.stderr').open('xb')as stderr:
   process=subprocess.Popen([sys.executable,'-B','-X','utf8',str(R/'tools/E1007_worker.py'),role,config,dest],cwd=R,stdout=stdout,stderr=stderr)
   try:code=process.wait(timeout=.2 if owned and c.get('faults',{}).get(role)=='deadline'else 60)
   except subprocess.TimeoutExpired:process.kill();code=process.wait();timeout=True
  tp=out+'/'+role+'_terminal.json';io.write(tp,dict(parent_pid=os.getpid(),child_pid=process.pid,started_utc=start,finished_utc=io.now(),returncode=code,timeout=timeout,child_ended=True));success=code==0 and not timeout and io.local(dest).is_file()and io.local(dest).stat().st_size<=16384;actors.append(dict(role=role,result=dest,terminal=tp,success=success))
  if success:
   v=io.read(dest);assert v['pid']==process.pid and v['parent_pid']==os.getpid()and v['role']==role;values.append(v)
 P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_ARCHIVE_DIRECTORY_CONTRACT';p=None;metadata_equal=ledger_equal=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_METADATA_ACTOR';P1='UNASSESSED'
 elif values[0]['status']!=values[1]['status']or values[0]['projection']!=values[1]['projection']:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 elif values[0]['status']=='COMPLETE':
  try:
   records=[]
   for v in values:
    f=io.local(v['complete_metadata_path']);expected=(json.dumps(v['projection'],sort_keys=True,separators=(',',':'),ensure_ascii=True)+'\n').encode('ascii')
    if not f.is_file()or f.stat().st_size>8192 or io.sha(v['complete_metadata_path'])!=v['complete_metadata_SHA256']or f.read_bytes()!=expected:raise ValueError('metadata bytes')
    records.append(expected)
   if records[0]!=records[1]:raise ValueError('complete metadata equality')
   entries=[v['ledger']for v in values];receipts=[io.read(e['receipt'])for e in entries]
   if not equal_complete(*[io.local(e['path'])for e in entries],*receipts,128*2**20):raise ValueError('whole ledger CRC/EOF/equality')
   candidate=values[0]['projection'];count=sum(s['directory']['directory_member_count']for s in candidate['archive_slots']if s['directory']is not None)
   if any(r['rows']!=count for r in receipts):raise ValueError('complete ledger row count')
   metadata_equal=True;p=candidate;P1=stage(p)
   if all(s['directory']is not None for s in candidate['archive_slots']):ledger_equal=True
  except(ValueError,OSError,EOFError,TypeError,KeyError):P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 if not owned:io.verify_source()
 paths=[config]+c['packets']+[f.relative_to(R).as_posix()for f in io.local(out).iterdir()if f.is_file()]
 for packet in c['packets']:paths.extend(f.relative_to(R).as_posix()for f in io.local(packet).parent.iterdir()if f.is_file())
 if not owned:paths.extend(f.relative_to(R).as_posix()for folder in [io.BASE+'/raw',io.BASE+'/source_run']for f in io.local(folder).rglob('*')if f.is_file())
 bindings={q:io.sha(q)for q in paths}
 if not owned:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({io.FREEZE:io.sha(io.FREEZE),io.BASE+'/launch_permit.json':io.sha(io.BASE+'/launch_permit.json')})
 return dict(utc=io.now(),P0=P0,P1=P1,prediction_pass=None if p is None else p['prediction_pass'],projection=p,complete_selected_metadata_bytes_identical=metadata_equal,complete_directory_ledgers_identical=ledger_equal,actors=actors,bindings=bindings,all_owned_children_ended=True,no_member_payload_or_native_admission=True)
if __name__=='__main__':
 a=run(io.BASE+'/actual_config.json',io.BASE+'/run');io.write(io.BASE+'/independent_audit.json',a);print('E1007 archive byte and full-directory audit ended; member payloads remain closed.')
