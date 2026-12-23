from pathlib import Path
import sys,os,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E998_io as io
from tools.E998_control import inspect_problem
from tools.E997_budget import Censored
args=sys.argv[1:];assert len(args)in [3,4];role,source,dest=args[:3];assert role in ['producer','reference']and io.local(dest).is_relative_to(R/io.BASE);owned_stop=len(args)==4
if owned_stop:assert args[3]=='--owned-censor'and io.local(source).is_relative_to(R/(io.BASE+'/qualification'))and io.local(dest).is_relative_to(R/(io.BASE+'/qualification'))
before=io.sha(source)
try:
 if io.local(source).stat().st_size>2**21:raise ValueError('source metadata cap')
 p=inspect_problem(io.read(source),dest.removesuffix('.json')+'_diagnostics.json',role,owned_stop=owned_stop);status='COMPLETE';error=None
except Censored as e:p=None;status='CENSORED';error=str(e)
except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError,OSError,EOFError,zlib.error):p=None;status='CONTRACT_REFUSAL';error='FIXED_CONTROL_OR_CERTIFICATE_FRAME_REFUSAL'
assert io.sha(source)==before;io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),raw_SHA256=before,status=status,projection=p,error_type=error));print('E998 actor ended; fixed constructed control only, numeric certificate metadata, no native input or new key search.')
