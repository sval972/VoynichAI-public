from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];role,ticket_path,out=sys.argv[1:];assert role in ['producer','reference']and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
destination=(R/out).resolve();qualification=destination.is_relative_to(R/'results/E900/v1/qualification');prefix=destination.parent/'source_cache'if qualification else R/'cache/E900'/role/'source_cache';assert prefix.is_relative_to(R)and not prefix.exists();prefix.mkdir(parents=True);sys.pycache_prefix=str(prefix);sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
t=read(ticket_path);ticket_SHA256=sha(ticket_path);assert type(t['qualification'])is bool and t['qualification']is qualification and t['role']==role and t['output_path']==out
if qualification:
 assert local(ticket_path).is_relative_to(local('results/E900/v1/qualification'))and local(out).is_relative_to(local('results/E900/v1/qualification'))
else:
 assert ticket_path=='results/E900/v1/tickets/'+role+'.json'and out=='results/E900/v1/run/'+role+'/receipt.json'and t['creator_pid']==os.getppid();p=read('results/E900/v1/launch_permit.json');g=read('logs/storage_resume_2026_10_03/OP_E900_launch_gate_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events']and not g['stop_reason']and g['finished_utc']<t['utc']and t['launch_permit_SHA256']==sha('results/E900/v1/launch_permit.json')
for k in ['profile','inventory','inputs']:assert sha(t[k+'_path'])==t[k+'_SHA256']
cfg=read(t['profile_path']);inventory=read(t['inventory_path']);inputs=read(t['inputs_path'])
for p,h in cfg['allowed_tool_files'].items():assert sha(p)==h,p
from tools.E900_runtime import execute
value=execute(role,cfg,inventory,inputs,str(prefix),local(out).parent.relative_to(R).as_posix(),qualification)
write(out,dict(utc=now(),pid=os.getpid(),parent_pid=os.getppid(),role=role,ticket_SHA256=ticket_SHA256,profile_SHA256=t['profile_SHA256'],input_plan_SHA256=t['inputs_SHA256'],qualification=qualification,source_cache_prefix=str(prefix),fresh_prefix_before_target_imports=True,value=value));print('E900 '+role+' bounded replay receipt complete')
