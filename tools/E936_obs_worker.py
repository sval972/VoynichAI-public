from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E936_io as io
role,source,view_return,dest=sys.argv[1:];assert role in ['A','B']
if role=='A':from tools.E936_observations import check
else:from tools.E936_observations_reference import check
before=io.sha(source);view_h=io.sha(view_return);v=io.read(view_return)
try:result=check(io.read(source),v['status']=='COMPLETE');status='COMPLETE'
except(ValueError,KeyError,TypeError):result=None;status='REFUSED'
assert io.sha(source)==before and io.sha(view_return)==view_h
io.write(dest,dict(role=role,pid=os.getpid(),parent_pid=os.getppid(),observation_SHA256=before,view_return_SHA256=view_h,status=status,result=result))
