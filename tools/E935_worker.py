from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E935_io as io
role,source,dest=sys.argv[1:];r=io.read(io.REG);assert role in ['A','B']and(source==r['source_raw']or io.local(source).is_relative_to(R/(io.BASE+'/qualification')))
if role=='A':from tools.E935_contract import project
else:from tools.E935_reference import project
before=io.sha(source);wanted=io.read(r['fixture_metadata']);assert io.sha(wanted['path'])==wanted['SHA256']
try:
 if io.local(source).stat().st_size>r['raw_cap']:raise ValueError('rawcap')
 value=project(io.read(source),io.read(r['tool_plan'])['calls'][0],wanted);status='COMPLETE'
except(ValueError,TypeError,KeyError,UnicodeError,OverflowError):value=None;status='REFUSED'
assert io.sha(source)==before
io.write(dest,dict(role=role,pid=os.getpid(),parent_pid=os.getppid(),raw_SHA256=before,status=status,result=value))
