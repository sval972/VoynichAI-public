from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E975_io as io
role,source,dest=sys.argv[1:];assert role in ['producer','reference']and io.local(dest).is_relative_to(R/io.BASE);before=io.sha(source)
try:
 if io.local(source).stat().st_size>2**21:raise ValueError('source metadata cap')
 if role=='producer':
  from tools.E975_redirect_A import inspect_problem
 else:
  from tools.E975_redirect_B import inspect_problem
 p=inspect_problem(io.read(source));status='COMPLETE';error=None
except(ValueError,TypeError,KeyError,UnicodeError,OverflowError):p=None;status='CONTRACT_REFUSAL';error='UNSUPPORTED_OWNED_PROBLEM'
assert io.sha(source)==before;io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),raw_SHA256=before,status=status,projection=p,error_type=error));print('E975 local label actor ended; no labels displayed or payload accessed.')
