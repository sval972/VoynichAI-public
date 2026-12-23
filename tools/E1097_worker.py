from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1097_io as io
from tools.E1096_runtime import gate
from tools.E1097_record import run
from tools.E1097_json_contract import persist
from tools.E1097_validator_A import check as A
from tools.E1097_validator_B import check as B
mode=sys.argv[1];assert len(sys.argv)==2 and mode in ['OWNED','MEASURED'];manifest=io.OWNED if mode=='OWNED' else io.FREEZE;assert io.verify(manifest)
if mode=='MEASURED':
    io.guard('OP_E1097_launch_gate_v1');permit=io.read(io.BASE+'/launch_permit.json');assert permit['freeze_SHA256']==io.sha(io.FREEZE)
profile=io.read(io.PROFILE)['profile'];root=io.BASE+'/'+mode;intent=root+'_intent.json';io.write(intent,dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),mode=mode,manifest=manifest,manifest_SHA256=io.sha(manifest),profile_SHA256=io.sha(io.PROFILE)))
entries=[]
def callback():entries.append('positive');return run(mode)
r=gate(profile,'ORDINARY_HTML','use_default',callback);assert r['gate_pass'] is True and entries==['positive']
result=dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),mode=mode,complete=True,primary=True,gate=r,manifest_SHA256=io.sha(manifest),profile_SHA256=io.sha(io.PROFILE))
stored=persist(io.local(root+'/result.json'),result);assert A(stored,result) and B(stored,result)
io.write(root+'/worker_terminal.json',dict(utc=io.now(),pid=os.getpid(),normal_worker_end=True,result_SHA256=io.sha(root+'/result.json'),record_SHA256=io.sha(root+'/record.json')))
print('E1097',mode,'whole invented record/save/read/worker terminal complete; source0.')
