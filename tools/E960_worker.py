from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E960_io as io
role,frame,dest,mode=sys.argv[1:];assert role in ['A','B']and mode in ['actual','qualification']
if mode=='actual':io.permit();assert frame==io.BASE+'/raw/frame.json'and dest==io.BASE+'/run/'+role+'.json'
else:assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [frame,dest])
before=io.sha(frame)
try:
 if role=='A':
  from tools.E960_identity_A import analyze
 else:
  from tools.E960_identity_B import analyze
 result=analyze(frame);status='COMPLETE';error=None
except(ValueError,TypeError,KeyError,UnicodeError,OverflowError)as e:result=None;status='REFUSED';error=type(e).__name__
assert io.sha(frame)==before;io.write(dest,dict(role=role,pid=os.getpid(),parent_pid=os.getppid(),frame_SHA256=before,status=status,error_type=error,result=result));print('E960 identity actor ended; no source body displayed.')
