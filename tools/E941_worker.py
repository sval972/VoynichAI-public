from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E941_io as io
role,source,dest=sys.argv[1:];assert role in ['A','B']and(source==io.BASE+'/raw/0.json'or io.local(source).is_relative_to(R/(io.BASE+'/qualification')))
if role=='A':from tools.E941_contract import project
else:from tools.E941_reference import project
before=io.sha(source)
try:
 if io.local(source).stat().st_size>2097152:raise ValueError('raw cap')
 result=project(io.read(source),io.read('data/metadata/E941_tool_plan.json')['calls'][0]);status='COMPLETE'
except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError):result=None;status='REFUSED'
assert io.sha(source)==before;io.write(dest,dict(role=role,pid=os.getpid(),parent_pid=os.getppid(),raw_SHA256=before,status=status,result=result))
