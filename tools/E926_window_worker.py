from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E926_io as io
role,source,dest=sys.argv[1:];assert role in ['producer','reference']
assert source==io.BASE+'/raw/0.json'or io.local(source).is_relative_to(R/(io.BASE+'/qualification'))
assert io.local(dest).is_relative_to(R/io.BASE)
if role=='producer':from tools.E926_contract import project
else:from tools.E926_reference import project
try:p=project(io.read(source),io.read('data/metadata/E926_tool_plan.json')['calls'][0]);status='COMPLETE';error=None
except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError)as e:p=None;status='NOT_READY_CONTRACT';error=type(e).__name__
io.write(dest,dict(role=role,raw_path=source,raw_SHA256=io.sha(source),projection=p,status=status,error_type=error))
