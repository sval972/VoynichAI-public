from pathlib import Path
import sys,os,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E995_io as io
args=sys.argv[1:];assert len(args)in [3,4];role,source,dest=args[:3];assert role in ['producer','reference']and io.local(dest).is_relative_to(R/io.BASE);owned_stop=len(args)==4
if owned_stop:assert args[3]=='--owned-stop'and io.local(source).is_relative_to(R/(io.BASE+'/qualification'))and io.local(dest).is_relative_to(R/(io.BASE+'/qualification'))
before=io.sha(source)
try:
 if io.local(source).stat().st_size>2**21:raise ValueError('source metadata cap')
 if role=='producer':
  from tools.E995_control_A import inspect_problem
 else:
  from tools.E995_control_B import inspect_problem
 p=inspect_problem(io.read(source),dest.removesuffix('.json')+'_diagnostics.json',**({'stop_after':0}if owned_stop else{}));status='COMPLETE';error=None
except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError,OSError,EOFError,zlib.error):p=None;status='CONTRACT_REFUSAL';error='LAST_ELIGIBLE_INPUT_OR_DOMAIN_OR_RECORDED_TRAIN_ROLE_REFUSAL'
assert io.sha(source)==before;io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),raw_SHA256=before,status=status,projection=p,error_type=error));print('E995 last-eligible actor ended; numeric/hash/neighbor IDs only, no native/resource words or operators human displayed.')
