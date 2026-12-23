from pathlib import Path
import sys,os,time,zlib,zipfile
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1016_io as io
from tools.E1016_problem import after
from tools.E991_ledger_io import Writer
def run(role,config,dest,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(dest).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert config==io.BASE+'/actual_config.json' and dest==io.BASE+'/run/'+role+'.json' and c==dict(problem=io.read(io.SPEC))
 fault=c.get('faults',{}).get(role)
 if fault=='failure':return 17
 if fault=='missing':return 0
 if fault=='deadline':time.sleep(2)
 from importlib import import_module
 project=import_module('tools.E1016_integrity_'+role).project;stem=dest[:-5];assets=stem+'_assets';p=None;ledger=None;files=[];error=None;status='COMPLETE';source_after=None;writer=None
 try:
  p,rows,files=project(c['problem'],assets,owned);path=stem+'_members.jsonl.gz';receipt=stem+'_receipt.json';writer=Writer(io.local(path),c['problem']['manifest_logical_cap'])
  for row in rows:writer.add(row)
  io.write(receipt,writer.receipt());ledger=dict(path=path,receipt=receipt)
 except (AssertionError,ValueError,OSError,EOFError,TypeError,KeyError,RuntimeError,zipfile.BadZipFile,zlib.error) as e:
  status='CONTRACT_REFUSAL';p=None;error=type(e).__name__
  if writer is not None:io.write(stem+'_partial_receipt.json',dict(logical_scope_complete=False,retained_complete_row_prefix=writer.receipt()))
 finally:
  try:after(c['problem']);source_after=True
  except (ValueError,OSError,KeyError,TypeError):source_after=False;status='SOURCE_IDENTITY_REFUSAL';p=None
 if fault=='disagreement' and p is not None:p['primary']='owned_fault'
 io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=p,ledger=ledger,member_files=files,assets=assets,source_archives_identity_after=source_after,private_error=error,opaque_only=True));return 0
if __name__=='__main__':sys.exit(run(sys.argv[1],sys.argv[2],sys.argv[3],len(sys.argv)==5 and sys.argv[4]=='OWNED'))
