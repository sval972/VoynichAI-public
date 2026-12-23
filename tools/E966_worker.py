from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E966_io as io
role,source,dest=sys.argv[1:];assert role in ['producer','reference']and io.local(dest).is_relative_to(R/io.BASE);before=io.sha(source)
try:
 if io.local(source).stat().st_size>2**21:raise ValueError('source metadata cap')
 if role=='producer':
  from tools.E966_labels_A import inspect_inventory
 else:
  from tools.E966_labels_B import inspect_inventory
 p=inspect_inventory(io.read(source));status='COMPLETE';error=None
except(ValueError,TypeError,KeyError,UnicodeError,OverflowError):p=None;status='CONTRACT_REFUSAL';error='UNSUPPORTED_METADATA'
assert io.sha(source)==before;io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),raw_SHA256=before,status=status,projection=p,error_type=error));print('E966 local label actor ended; no labels displayed or payload accessed.')
