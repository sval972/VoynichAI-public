from pathlib import Path
import sys,os,time,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1028_io as io
from tools.E1018_data import load
from tools.E991_ledger_io import Writer
from tools.E1028_audit import summarize
def run(role,config,dest,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(dest).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert config==io.BASE+'/actual_config.json' and dest==io.BASE+'/run/'+role+'.json' and c==io.config()
 assert type(c['pair_count'])is int and type(c['group_count'])is int and c['pair_count']==2*c['group_count'];fault=c.get('faults',{}).get(role)
 if fault=='failure':return 17
 if fault=='missing':return 0
 if fault=='deadline':time.sleep(2)
 from importlib import import_module
 calculate=import_module('tools.E1028_model_'+role).calculate;stem=dest[:-5];status='COMPLETE';projection=None;error=None;ledgers={};writers={}
 try:
  cases=load(c['inputs'][role],c['pair_count'],c['dimensions']);result=calculate([p for p,plane,s in cases],[(c['dimensions'][0],c['dimensions'][1],plane) for p,plane,s in cases])
  for name,cap in [('scores',8*2**20),('groups',131072)]:
   path=stem+'_'+name+'.jsonl.gz';w=Writer(io.local(path),cap);writers[name]=w
   for row in result['cells' if name=='scores' else 'groups']:w.add(row)
   receipt=stem+'_'+name+'_receipt.json';io.write(receipt,w.receipt());ledgers[name]=dict(path=path,receipt=receipt)
  projection=summarize(result['cells'],result['groups'],c['pair_count'],c['group_count'])
 except (AssertionError,ValueError,OSError,EOFError,KeyError,TypeError,ZeroDivisionError,OverflowError,zlib.error,io.Unsupported) as e:status='CONTRACT_REFUSAL';error=type(e).__name__
 finally:
  for name,w in writers.items():
   if not w.closed:io.write(stem+'_'+name+'_partial_receipt.json',dict(logical_scope_complete=False,prefix=w.receipt()))
 if fault=='disagreement' and projection is not None:projection['secondary']='owned_fault'
 io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=projection,ledgers=ledgers,private_error=error,new_model_not_original_repair=True));return 0
if __name__=='__main__':sys.exit(run(sys.argv[1],sys.argv[2],sys.argv[3],len(sys.argv)==5 and sys.argv[4]=='OWNED'))
