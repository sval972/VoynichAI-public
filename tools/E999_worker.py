from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E999_io as io
from tools.E999_source_contract import validate
from tools.E991_ledger_io import Writer
role,source,dest=sys.argv[1:];assert role in ['producer','reference']and io.local(dest).is_relative_to(R/io.BASE);synthetic=io.local(source).is_relative_to(R/(io.BASE+'/qualification'));before=io.sha(source);raw=None;rawhash=None
try:
 s=io.read(source);raw=validate(s,synthetic);rawhash=io.sha(raw);e=io.read(raw)
 if not synthetic:
  original=io.read(io.BASE+'/raw/return_value.json');assert original==e['return_value']
 if role=='producer':
  from tools.E999_selector_A import project
 else:
  from tools.E999_selector_B import project
 p=project(e,s['call']);p['raw_wrapper_bytes']=io.local(raw).stat().st_size;p['raw_wrapper_SHA256']=rawhash;assert io.sha(raw)==rawhash
 stem=dest.removesuffix('.json');writer=Writer(io.local(stem+'_ledger.jsonl.gz'),2**21)
 try:writer.add(p);receipt=writer.receipt()
 finally:writer.close()
 io.write(stem+'_ledger_complete.json',receipt);status='COMPLETE';error=None
except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError,OSError,EOFError):p=None;status='CONTRACT_REFUSAL';error='MANAGED_RETURN_OR_LITERAL_CONTRACT_REFUSAL'
assert io.sha(source)==before
if rawhash is not None:assert io.sha(raw)==rawhash
io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),raw_SHA256=before,status=status,projection=p,error_type=error));print('E999 locator metadata actor ended; no source prose/private errors or dataset/native admission.')
