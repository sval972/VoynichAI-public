from pathlib import Path
import sys,os,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now,owned,WORKER
from tools.E841_io import BUNDLED
from tools.LR154_verify import process
base='results/operations/E876_runtime_identity_20261019';(R/base).mkdir();records=[];files={}
for mode,exe in [('base',WORKER),('bundled',BUNDLED)]:
 out=base+'/'+mode+'.json';command=[exe,'-I','-S','-B','-X','utf8','tools/E876_runtime_identity_worker.py',mode,out];begin=now();s=owned(command,base+'/'+mode,30);write(base+'/'+mode+'_supervisor.json',s);assert s['returncode']==0 and not s['timeout'] and s['child_ended'],s['stderr'];l,v=process(base+'/'+mode,command,os.getpid(),30,begin,now());r=read(out);assert l['utc']<=r['utc']<=s['utc'] and r['pid']==s['child_pid'] and r['parent_pid']==os.getpid() and r['no_QueryDosDevice_CreateFile_GetFileType_WriteFile_calls'] and r['no_target_imports'] and r['WCHAR_bytes']==2 and r['pointer_bytes']==8;records.append(dict(path=out,SHA256=sha(out)))
 for f in r['runtime_files']:
  if f['path']in files:assert files[f['path']]==f
  files[f['path']]=f
write(base+'/identity.json',dict(utc=now(),runtime_files=[files[k] for k in sorted(files)],records=records,all_owned_children_ended=True,selected_fingerprints_not_complete_OS_attestation=True,no_device_probe_or_target_imports=True));print(json.dumps(dict(runtime_files=len(files),children=2,device_probe=False)))
