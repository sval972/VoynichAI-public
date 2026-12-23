from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E927_io as io
role,source,windowfile,dest=sys.argv[1:];assert role in ['producer','reference']
assert all(io.local(p).is_relative_to(R/io.BASE)for p in [source,windowfile,dest])
if role=='producer':from tools.E927_claims import check
else:from tools.E927_claims_reference import check
try:
 c=io.read(source);p=io.read(windowfile);v=check(c,p['window'],p['tool_raised']);status='COMPLETE';error=None
except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError)as e:v=None;status='NOT_READY_CONTRACT';error=type(e).__name__
io.write(dest,dict(role=role,status=status,result=v,error_type=error,claims_SHA256=io.sha(source),window_SHA256=io.sha(windowfile)))
