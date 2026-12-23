from pathlib import Path
import sys,os,time,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1014_io as io
def run(role,config,dest,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(dest).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert config==io.BASE+'/actual_config.json' and dest==io.BASE+'/run/'+role+'.json' and c==dict(inputs=io.read(io.SPEC)['inputs'],root=io.read(io.SPEC)['root_tree_SHA1'],expected_rows=36)
 fault=c.get('faults',{}).get(role)
 if fault=='failure':return 17
 if fault=='missing':return 0
 if fault=='deadline':time.sleep(2)
 from importlib import import_module
 query=import_module('tools.E1014_query_'+role).query;ledger=dest[:-5]+'_classification.jsonl';projection=None;status='COMPLETE';error=None
 try:
  projection,rows=query(c['inputs'][role],c['root'],c.get('expected_rows'))
  with io.local(ledger).open('xb') as f:
   for row in rows:
    raw=io.canonical(row)
    if f.tell()+len(raw)>2**20:f.write(raw[:2**20+1-f.tell()]);raise ValueError('classification cap')
    f.write(raw)
 except (AssertionError,ValueError,OSError,EOFError,TypeError,KeyError,OverflowError,zlib.error) as e:
  status='CONTRACT_REFUSAL';projection=None;error=type(e).__name__
  if not io.local(ledger).exists():io.local(ledger).open('xb').write(io.canonical(dict(contract_refusal=True)))
 if fault=='ledger_mutation':
  with io.local(ledger).open('ab') as f:f.write(b'owned')
 if fault=='ledger_truncation':
  with io.local(ledger).open('r+b') as f:f.truncate(max(0,io.local(ledger).stat().st_size-1))
 if fault=='disagreement' and projection is not None:projection['primary']='owned_fault'
 io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=projection,ledger=dict(path=ledger,bytes=io.local(ledger).stat().st_size,SHA256=io.sha(ledger)),private_error=error));return 0
if __name__=='__main__':sys.exit(run(sys.argv[1],sys.argv[2],sys.argv[3],len(sys.argv)==5 and sys.argv[4]=='OWNED'))
