from pathlib import Path
import sys,os,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1039_io as io
from tools.E1039_writer import Writer
def run(role,config,dest,owned=False):
 c=io.read(config);p=c['problem'];fault=c.get('faults',{}).get(role)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(dest).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert c==dict(problem=io.read(io.SPEC))and config==io.BASE+'/actual_config.json'and dest==io.BASE+'/run/'+role+'.json'
 if fault=='failure':return 17
 if fault=='missing':return 0
 if fault=='deadline':time.sleep(2)
 io.validate(p,owned);path=dest[:-5]+'_records.jsonl.gz';writer=Writer(path,p);status='COMPLETE';summary=None;error=None
 try:
  from importlib import import_module
  parser=import_module('tools.E1039_parser_'+role);stats=import_module('tools.E1039_stats_'+role).Stats();raw=io.local(p['inputs'][role]['path']).read_bytes()
  for row in parser.parse(raw,p):writer.add(row);stats.add(row)
  summary=stats.finish(p)
 except Exception as e:status='CONTRACT_REFUSAL';error=dict(type=type(e).__name__,condition=str(e),offset=getattr(e,'offset',None),reason=getattr(e,'reason',None))
 finally:
  receipt=writer.receipt()
  if receipt['status']=='INCOMPLETE_CONTAINER':status='CONTRACT_REFUSAL';summary=None;error=dict(type='CompressedCap',condition='compressed_ledger_cap')
  elif status!='COMPLETE':receipt['status']='INCOMPLETE_SOURCE_PARSE'
  try:io.after(p);unchanged=True
  except Exception:unchanged=False
 assert receipt['compressed_bytes']<=p['ledger_compressed_cap']+1
 if receipt['compressed_bytes']>p['ledger_compressed_cap']:assert receipt['status']=='INCOMPLETE_CONTAINER'and summary is None
 rp=dest[:-5]+'_records_receipt.json';io.write(rp,receipt)
 if fault=='disagreement'and summary is not None:summary=dict(summary,primary='OWNED_FAULT')
 io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=summary,records=dict(path=path,receipt=rp,path_SHA256=io.sha(path),receipt_SHA256=io.sha(rp)),inputs_identity_after=unchanged,private_error=error));return 0
if __name__=='__main__':sys.exit(run(sys.argv[1],sys.argv[2],sys.argv[3],len(sys.argv)==5 and sys.argv[4]=='OWNED'))
