from pathlib import Path
import sys,os,time,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1015_io as io
from tools.E991_ledger_io import Writer
def run(role,config,dest,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(dest).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert config==io.BASE+'/actual_config.json' and dest==io.BASE+'/run/'+role+'.json' and c==io.read(io.BASE+'/actual_config.json') and set(c)=={'problems'}
 fault=c.get('faults',{}).get(role)
 if fault=='failure':return 17
 if fault=='missing':return 0
 if fault=='deadline':time.sleep(2)
 from importlib import import_module
 project=import_module('tools.E1015_metadata_'+role).project;stem=dest[:-5];ledger=dict(path=stem+'_selection.jsonl.gz',receipt=stem+'_receipt.json');p=None;status='COMPLETE';error=None;writer=None
 try:
  p,rows=project(c['problems'][role]);writer=Writer(io.local(ledger['path']),131072)
  for row in rows:writer.add(row)
  io.write(ledger['receipt'],writer.receipt())
 except (AssertionError,ValueError,OSError,EOFError,TypeError,KeyError,zlib.error) as e:
  status='CONTRACT_REFUSAL';p=None;error=type(e).__name__
  if writer is not None:io.write(stem+'_partial_receipt.json',dict(logical_scope_complete=False,prefix=writer.receipt()))
 if fault=='disagreement' and p is not None:p['primary']='owned_fault'
 io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=p,ledger=ledger,private_error=error));return 0
if __name__=='__main__':sys.exit(run(sys.argv[1],sys.argv[2],sys.argv[3],len(sys.argv)==5 and sys.argv[4]=='OWNED'))
