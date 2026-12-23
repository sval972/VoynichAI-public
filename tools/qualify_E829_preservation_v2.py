from pathlib import Path
import sys,copy,hashlib,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E829_io as io
from tools.E829_preservation_v2 import validate_failure,PARTIAL
raw={'stdout':b'','stderr':b'SYNTHETIC failure'}
l=dict(child_pid=10,parent_pid=5,command=['SYNTHETIC'],utc='2026-01-01T00:00:01+00:00')
s=dict(**l,child_ended=True,timeout=False,returncode=1);s['utc']='2026-01-01T00:00:02+00:00'
for k,v in raw.items():s[k+'_raw']=dict(path='SYNTHETIC',bytes=len(v),sha256=hashlib.sha256(v).hexdigest())
g=dict(worker_pid=5,worker_returncode=1,storage_events=[],stop_reason=None,started_utc='2026-01-01T00:00:00+00:00',finished_utc='2026-01-01T00:00:03+00:00')
cases=[]
for mode in ['valid','success','live','timeout','pid','parent','command','guard_success','dirty','stop','time','naive_time','raw_size','raw_hash','guard_present','audit_present','bool_return']:
 a,b,c,d=copy.deepcopy((l,s,g,raw));args={}
 if mode=='success':b['returncode']=0
 elif mode=='live':b['child_ended']=False
 elif mode=='timeout':b['timeout']=True
 elif mode=='pid':b['child_pid']=11
 elif mode=='parent':c['worker_pid']=6
 elif mode=='command':b['command']=['OTHER']
 elif mode=='guard_success':c['worker_returncode']=0
 elif mode=='dirty':c['storage_events']=[dict(id=154)]
 elif mode=='stop':c['stop_reason']='STOP'
 elif mode=='time':c['finished_utc']=c['started_utc']
 elif mode=='naive_time':a['utc']='2026-01-01T00:00:01'
 elif mode=='raw_size':b['stderr_raw']['bytes']+=1
 elif mode=='raw_hash':d['stderr']=b'WRONG'
 elif mode=='guard_present':args['registration_guard_exists']=True
 elif mode=='audit_present':args['original_audit_exists']=True
 elif mode=='bool_return':b['returncode']=True
 try:v=validate_failure(a,b,c,d,**args)
 except AssertionError:assert mode!='valid'
 else:assert mode=='valid' and v==PARTIAL
 cases.append(mode)
io.write('results/E829/preservation_qualification_v2.json',dict(utc=io.now(),status='PASS',source_free=True,cases=cases,case_count=len(cases),no_new_process_launcher_or_historical_source=True,synthetic_receipts_not_actual_guards=True))
print(json.dumps(dict(status='PASS',cases=len(cases))))
