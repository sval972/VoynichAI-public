from pathlib import Path
import sys,os,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1005_io as io
from tools.E1005_view import stage
from tools.E991_ledger_io import equal_complete
def run(config,out,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.verify_source();assert config==io.BASE+'/actual_config.json'and out==io.BASE+'/run'and set(c)=={'packets'}
 io.local(out).mkdir(exist_ok=False);actors=[];values=[]
 for role in ['A','B']:
  dest=out+'/'+role+'.json';started=io.now();timeout=False
  with io.local(out+'/'+role+'.stdout').open('xb')as stdout,io.local(out+'/'+role+'.stderr').open('xb')as stderr:
   process=subprocess.Popen([sys.executable,'-B','-X','utf8',str(R/'tools/E1005_tree_worker.py'),role,config,dest],cwd=R,stdout=stdout,stderr=stderr)
   try:code=process.wait(timeout=.2 if owned and c.get('faults',{}).get(role)=='deadline'else 20)
   except subprocess.TimeoutExpired:process.kill();code=process.wait();timeout=True
  terminal=dict(parent_pid=os.getpid(),child_pid=process.pid,started_utc=started,finished_utc=io.now(),returncode=code,timeout=timeout,child_ended=True);tp=out+'/'+role+'_terminal.json';io.write(tp,terminal);success=code==0 and not timeout and io.local(dest).is_file()and io.local(dest).stat().st_size<=16384;actors.append(dict(role=role,result=dest,terminal=tp,success=success))
  if success:
   v=io.read(dest);assert v['pid']==process.pid and v['parent_pid']==os.getpid()and v['role']==role;values.append(v)
 P0='PASS_SCOPED_PROVENANCE';p=None;P1='NOT_READY_TREE_METADATA_CONTRACT';metadata_equal=ledger_equal=root_equal=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_METADATA_ACTOR';P1='UNASSESSED'
 elif values[0]['status']!=values[1]['status']or values[0]['projection']!=values[1]['projection']:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 elif values[0]['status']=='COMPLETE':
  try:
   records=[]
   for v in values:
    path=io.local(v['complete_metadata_path']);expected=(json.dumps(v['projection'],ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n').encode('ascii')
    if not path.is_file()or path.stat().st_size>8192 or io.sha(v['complete_metadata_path'])!=v['complete_metadata_SHA256']or path.read_bytes()!=expected:raise ValueError('metadata bytes')
    records.append(expected)
   if records[0]!=records[1]:raise ValueError('metadata equality')
   for name in ['nodes','certificates']:
    entries=[v['ledgers'][name]for v in values];receipts=[io.read(e['receipt'])for e in entries]
    if not equal_complete(*[io.local(e['path'])for e in entries],*receipts,4*2**20):raise ValueError('whole ledger equality/CRC/EOF')
   candidate=values[0]['projection'];inventory=candidate['inventory']
   if inventory is not None:
    for v in values:
     for name,number in [('nodes',inventory['returned_nodes']),('certificates',inventory['directory_certificates'])]:
      if io.read(v['ledgers'][name]['receipt'])['rows']!=number:raise ValueError('complete row counts')
    payloads=[]
    for v in values:
     root=v['root_payload'];file=io.local(root['path'])
     if not file.is_file()or file.stat().st_size!=root['bytes']or io.sha(root['path'])!=root['SHA256']:raise ValueError('root payload frame')
     payloads.append(file.read_bytes())
    if payloads[0]!=payloads[1]:raise ValueError('root payload bytes differ')
    ledger_equal=root_equal=True
   elif any(v['root_payload']is not None for v in values):raise ValueError('unavailable root payload must be absent')
   metadata_equal=True;p=candidate;P1=stage(p)
  except(ValueError,OSError,EOFError,TypeError,KeyError):P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 if not owned:io.verify_source()
 paths=[config]+c['packets']+[file.relative_to(R).as_posix()for file in io.local(out).iterdir()if file.is_file()]
 for packet in c['packets']:paths.extend(file.relative_to(R).as_posix()for file in io.local(packet).parent.iterdir()if file.is_file())
 if not owned:paths.extend(file.relative_to(R).as_posix()for folder in [io.BASE+'/raw',io.BASE+'/source_run']for file in io.local(folder).rglob('*')if file.is_file())
 bindings={path:io.sha(path)for path in paths}
 if not owned:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({io.FREEZE:io.sha(io.FREEZE),io.BASE+'/launch_permit.json':io.sha(io.BASE+'/launch_permit.json')})
 return dict(utc=io.now(),P0=P0,P1=P1,prediction_pass=None if p is None else p['prediction_pass'],background_candidate_condition=None if p is None else p['background_candidate_condition'],projection=p,complete_selected_metadata_bytes_identical=metadata_equal,complete_node_certificate_ledgers_identical=ledger_equal,root_payload_bytes_identical=root_equal,actors=actors,bindings=bindings,all_owned_children_ended=True,no_blob_archive_image_stroke_or_native_admission=True)
def main():
 a=run(io.BASE+'/actual_config.json',io.BASE+'/run');io.write(io.BASE+'/independent_audit.json',a);print('E1005 complete pinned-tree metadata/directory-object audit ended; no file payload admitted.')
if __name__=='__main__':main()
