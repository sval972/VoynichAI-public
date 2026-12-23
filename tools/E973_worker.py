from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E973_io as io
role,source,dest=sys.argv[1:];assert role in ['producer','reference']and io.local(dest).is_relative_to(R/io.BASE);before=io.sha(source)
try:
 if role=='producer':
  from tools.E973_catalogue_A import inspect_packet as project
 else:
  from tools.E973_catalogue_B import inspect_packet as project
 p=project(source);status='COMPLETE';error=None
except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError):p=None;status='CONTRACT_REFUSAL';error='UNSUPPORTED_CATALOGUE_PACKET'
assert io.sha(source)==before;io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),raw_SHA256=before,status=status,projection=p,error_type=error));print('E973 location actor ended; raw headers and private errors not displayed.')
