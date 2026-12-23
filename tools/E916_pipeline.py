import os,time
from tools import E916_io as io
def command(role,source,dest):return [io.WORKER,'-I','-S','-B','-X','utf8','tools/E916_worker.py',role,source,dest]
def run(inputs,out,synthetic=False,owner=io.owned,clock=time.monotonic):
 if synthetic:
  assert io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))and all(io.local(p).is_relative_to(io.local(io.BASE+'/qualification'))for p in inputs.values())
 else:
  assert out==io.BASE+'/run'and inputs=={k:v['path']for k,v in io.read(io.REG)['sources'].items()};io.permit()
 io.local(out).mkdir(parents=True,exist_ok=False);begin=clock();actors=[];ready=True;reason='COMPLETE'
 io.write(out+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),inputs=inputs,synthetic=synthetic,deadline=60))
 for role in ['producer','reference']:
  left=60-(clock()-begin)
  if left<=0:ready=False;reason='TOTAL_DEADLINE';break
  dest=out+'/'+role+'.json';s=owner(command(role,inputs[role],dest),out+'/'+role+'_child',min(20,left))
  io.write(out+'/'+role+'_child_supervisor.json',s);actors.append(role)
  if s['returncode']or s['timeout']or not io.local(dest).is_file():ready=False;reason='FAILED_OR_MISSING_WORKER';break
 seconds=clock()-begin
 if seconds>60:ready=False;reason='TOTAL_DEADLINE'
 io.write(out+'/summary.json',dict(utc=io.now(),actors=actors,ready=ready,reason=reason,seconds=seconds,
  all_owned_children_ended=all(io.read(out+'/'+r+'_child_supervisor.json')['child_ended']for r in actors)))
 return ready
def verify(inputs,out,synthetic=False):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['inputs']==inputs and start['synthetic']is synthetic and start['deadline']==60 and end['all_owned_children_ended']
 assert end['actors']in [[],['producer'],['producer','reference']];good=True;last=start['utc']
 for role in end['actors']:
  stem=out+'/'+role+'_child';l=io.read(stem+'_launch.json');s=io.read(stem+'_supervisor.json');dest=out+'/'+role+'.json'
  assert l['command']==s['command']==command(role,inputs[role],dest)and l['child_pid']==s['child_pid']and l['parent_pid']==s['parent_pid']==start['parent_pid']
  assert last<=l['utc']<=s['utc']<=end['utc']and 0<l['timeout_seconds']<=20 and s['child_ended']and s['project_TEMP_and_cache']and s['environment_paths_removed'];last=s['utc']
  for key in ['stdout','stderr']:
   path=stem+'_'+key+'.bin';b=io.local(path).read_bytes();assert s[key+'_raw']['path']==path and s[key+'_raw']['bytes']==len(b)and s[key+'_raw']['sha256']==io.sha(path)
   if s[key+'_UTF8_valid']:assert b.decode('utf8','strict')==s[key]
  if s['returncode']or s['timeout']or not io.local(dest).is_file():good=False
  else:
   w=io.read(dest);assert w['pid']==s['child_pid']and l['utc']<=w['utc']<=s['utc']and w['role']==role and w['source_path']==inputs[role]and w['source_bytes']==io.local(inputs[role]).stat().st_size
   assert w['source_SHA256']==w['source_after_SHA256']==io.sha(inputs[role])and w['isolated_no_site_no_bytecode']is True and w['no_HTML_reparse_network_paper_native_or_model']is True
 expected=good and end['actors']==['producer','reference']and end['seconds']<=60;assert end['ready']is expected
 for role in ['producer','reference']:
  if role not in end['actors']:assert not io.local(out+'/'+role+'_child_launch.json').exists()
 return dict(ready=expected,all_owned_children_ended=True,started_roles=end['actors'],seconds=end['seconds'])
