from pathlib import Path
import sys,os,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1026_io as io
def run(role,config,dest,owned=False):
 c=io.read(config)
 if owned:assert all(io.local(p).is_relative_to(io.local(io.BASE+'/qualification')) for p in [config,dest,c['source']])
 else:io.source();assert c==dict(source=io.SOURCE) and config==io.BASE+'/actual_config.json' and dest==io.BASE+'/run/'+role+'.json'
 fault=c.get('faults',{}).get(role)
 if fault=='failure':return 17
 if fault=='missing':return 0
 if fault=='deadline':time.sleep(2)
 from importlib import import_module
 project=import_module('tools.E1026_headers_'+role).project;before={p.relative_to(R).as_posix():io.sha(p.relative_to(R).as_posix()) for p in io.local(c['source']).parent.iterdir() if p.is_file()};status='COMPLETE';projection=None;error=None
 try:projection=project(c['source']);assert all(io.sha(p)==h for p,h in before.items())
 except (AssertionError,OSError,ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError):status='CONTRACT_REFUSAL';error='HEAD_PACKET_OR_HEADER_CONTRACT'
 if fault=='disagreement' and projection is not None:projection['primary']='owned_fault'
 path=dest[:-5]+'_ledger.jsonl';raw=io.canonical(projection);assert len(raw)<=65536;io.local(path).open('xb').write(raw);io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=projection,ledger=dict(path=path,bytes=len(raw),SHA256=io.sha(path)),source_bindings=before,private_error=error));return 0
if __name__=='__main__':sys.exit(run(sys.argv[1],sys.argv[2],sys.argv[3],len(sys.argv)==5 and sys.argv[4]=='OWNED'))
