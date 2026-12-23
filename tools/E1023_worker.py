from pathlib import Path
import sys,os,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1023_io as io
def run(role,config,dest,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and all(io.local(c[k]).is_relative_to(io.local(io.BASE+'/qualification')) for k in ['raw','original'])
 else:io.source();assert c==io.config() and config==io.BASE+'/actual_config.json' and dest==io.BASE+'/run/'+role+'.json'
 fault=c.get('faults',{}).get(role)
 if fault=='failure':return 17
 if fault=='missing':return 0
 if fault=='deadline':time.sleep(2)
 from importlib import import_module
 frame=import_module('tools.E1000_frame_'+role);project=import_module('tools.E1023_document_'+role).project;parse=frame.parse if role=='A' else frame.decode;status='COMPLETE';p=None;f=None;error=None;before={}
 try:
  for k in ['raw','original']:
   assert io.local(c[k]).stat().st_size<=4*2**20;before[c[k]]=io.sha(c[k])
  raw=io.local(c['raw']).read_bytes();original=io.local(c['original']).read_bytes();f=frame.evaluate(raw,original,c['call'])
  if all(v is True for v in f['checks'].values()):p=project(parse(raw),c['call']);p['prediction_pass']=None
  assert all(io.sha(path)==h for path,h in before.items())
 except (AssertionError,OSError,ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError) as e:status='CONTRACT_REFUSAL';error=dict(exception_class=type(e).__name__,message=str(e))
 if fault=='disagreement' and p is not None:p['prediction_pass']='owned_fault'
 path=dest[:-5]+'_ledger.jsonl';b=io.canonical(dict(frame=f,projection=p));assert len(b)<=2**21;io.local(path).open('xb').write(b)
 io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=p,frame=f,source_bindings=before,ledger=dict(path=path,bytes=len(b),SHA256=io.sha(path)),private_error=error));return 0
if __name__=='__main__':sys.exit(run(sys.argv[1],sys.argv[2],sys.argv[3],len(sys.argv)==5 and sys.argv[4]=='OWNED'))
