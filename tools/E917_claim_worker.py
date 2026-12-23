from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local
role,source,windowfile,dest=sys.argv[1:]
assert role in ['producer','reference']
assert local(source).is_relative_to(R/'results/E917/v1')and local(windowfile).is_relative_to(R/'results/E917/v1')and local(dest).is_relative_to(R/'results/E917/v1')
if role=='producer':from tools.E917_claims import check
else:from tools.E917_claims_reference import check
c=read(source);p=read(windowfile)
try:result=check(c,p['window'],p['tool_raised']);status='COMPLETE'
except(ValueError,TypeError,KeyError,UnicodeError,OverflowError):result=None;status='NOT_READY_CONTRACT'
write(dest,dict(role=role,status=status,result=result,claims_SHA256=sha(source),window_SHA256=sha(windowfile)))
