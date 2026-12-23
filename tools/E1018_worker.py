from pathlib import Path
import sys,os,time,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1018_io as io
from tools.E1018_data import load,summarize
from tools.E991_ledger_io import Writer
def run(role,config,dest,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(dest).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert config==io.BASE+'/actual_config.json' and dest==io.BASE+'/run/'+role+'.json' and c==io.config()
 fault=c.get('faults',{}).get(role)
 if fault=='failure':return 17
 if fault=='missing':return 0
 if fault=='deadline':time.sleep(2)
 from importlib import import_module
 measure=import_module('tools.E1018_domain_'+role).measure;stem=dest[:-5];descriptor=dict(path=stem+'_domain.jsonl.gz',receipt=stem+'_domain_receipt.json');writer=None;status='COMPLETE';projection=None;error=None
 try:
  cases=load(c['inputs'][role],c['pair_count'],c['dimensions']);writer=Writer(io.local(descriptor['path']),2**20);rows=[]
  for points,plane,source in cases:
   row=dict(source,**measure(points,*c['dimensions'],plane));writer.add(row);rows.append(row)
  io.write(descriptor['receipt'],writer.receipt());projection=summarize(rows)
 except (AssertionError,ValueError,OSError,EOFError,KeyError,TypeError,ZeroDivisionError,OverflowError,zlib.error) as e:
  status='CONTRACT_REFUSAL';error=type(e).__name__
 finally:
  if writer is not None and not writer.closed:io.write(stem+'_domain_partial_receipt.json',dict(logical_scope_complete=False,prefix=writer.receipt()))
 if fault=='disagreement' and projection is not None:projection['secondary']='owned_fault'
 io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=projection,ledger=descriptor,private_error=error,no_model_scores=True));return 0
if __name__=='__main__':sys.exit(run(sys.argv[1],sys.argv[2],sys.argv[3],len(sys.argv)==5 and sys.argv[4]=='OWNED'))
