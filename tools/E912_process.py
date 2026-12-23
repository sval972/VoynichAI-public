"""Owned finite-worker orchestration and receipt checks; no scientific selector."""
import os,time
from tools import E912_io as io
def command(role,mode,out):return [io.WORKER,'-I','-S','-B','-X','utf8','tools/E912_worker.py',role,mode,out+'/'+role]
def drive(out,mode,owner=io.owned,clock=time.monotonic):
 if mode=='actual4':assert out==io.BASE+'/run';io.permit()
 else:assert mode=='qualification3'and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 io.local(out).mkdir(parents=True,exist_ok=False);begin=clock();actors=[];ready=True;reason='COMPLETE'
 io.write(out+'/pipeline_start.json',dict(utc=io.now(),parent_pid=os.getpid(),mode=mode,deadline=150))
 for role in ['A','B']:
  left=150-(clock()-begin)
  if left<=0:ready=False;reason='TOTAL_DEADLINE';break
  stem=out+'/'+role+'_child';s=owner(command(role,mode,out),stem,min(60,left));io.write(stem+'_supervisor.json',s);actors.append(role)
  if s['returncode']!=0 or s['timeout']:ready=False;reason='WORKER_FAILED_OR_TIMED_OUT';break
  if not all(io.local(out+'/'+role+'/'+p).is_file()for p in ['start.json','scores.bin','graph_SHA256.bin','result.json']):ready=False;reason='MISSING_REQUIRED_OUTPUT';break
 elapsed=clock()-begin
 if elapsed>150:ready=False;reason='TOTAL_DEADLINE'
 io.write(out+'/pipeline_summary.json',dict(utc=io.now(),seconds=elapsed,actors=actors,ready=ready,reason=reason,
  all_owned_children_ended=all(io.read(out+'/'+role+'_child_supervisor.json')['child_ended']for role in actors),synthetic_only=True))
 return ready

def verify_drive(out,mode):
 start=io.read(out+'/pipeline_start.json');end=io.read(out+'/pipeline_summary.json')
 assert start['mode']==mode and start['deadline']==150 and end['all_owned_children_ended']and end['synthetic_only']
 assert end['actors']in [[],['A'],['A','B']];last=start['utc'];good=True
 for role in end['actors']:
  stem=out+'/'+role+'_child';l=io.read(stem+'_launch.json');s=io.read(stem+'_supervisor.json')
  assert l['command']==s['command']==command(role,mode,out)and l['child_pid']==s['child_pid']and l['parent_pid']==s['parent_pid']==start['parent_pid']
  assert last<=l['utc']<=s['utc']<=end['utc']and 0<l['timeout_seconds']<=60 and s['child_ended']and s['environment_paths_removed']and s['project_TEMP_and_cache'];last=s['utc']
  for k in ['stdout','stderr']:
   p=s[k+'_raw']['path'];raw=io.local(p).read_bytes();assert p==stem+'_'+k+'.bin'and len(raw)==s[k+'_raw']['bytes']and io.sha(p)==s[k+'_raw']['sha256']
   if s[k+'_UTF8_valid']:assert raw.decode('utf8',errors='strict')==s[k]
  complete=s['returncode']==0 and not s['timeout']and all(io.local(out+'/'+role+'/'+p).is_file()for p in ['start.json','scores.bin','graph_SHA256.bin','result.json'])
  if complete:
   w=io.read(out+'/'+role+'/start.json');assert w['pid']==s['child_pid']and w['role']==role and w['mode']==mode and w['isolated']==w['no_site']==1 and w['dont_write_bytecode']is True
  else:good=False
 expected=good and end['actors']==['A','B']and end['seconds']<=150
 assert end['ready']is expected
 for role in ['A','B']:
  if role not in end['actors']:assert not io.local(out+'/'+role+'_child_launch.json').exists()
 return dict(ready=expected,all_owned_children_ended=True,started_roles=end['actors'],seconds=end['seconds'])
