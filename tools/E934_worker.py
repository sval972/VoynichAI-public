from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E934_io as io
role,source,dest=sys.argv[1:];assert role in ['A','B']and(io.local(source)==R/(io.BASE+'/raw/0.json')or io.local(source).is_relative_to(R/(io.BASE+'/qualification')))
if role=='A':from tools.E934_contract import project
else:from tools.E934_reference import project
before=io.sha(source);expected=io.read('data/metadata/E934_owned_fixture.json');assert io.sha(expected['path'])==expected['SHA256']
try:
 if io.local(source).stat().st_size>2**20:raise ValueError('rawfilecap')
 value=project(io.read(source),io.read('data/metadata/E934_tool_plan.json')['calls'][0],expected);status='COMPLETE';error=None
except(ValueError,TypeError,KeyError,UnicodeError,OverflowError):value=None;status='REFUSED';error='ENVELOPE_OR_REPRESENTATION_CONTRACT'
assert io.sha(source)==before
io.write(dest,dict(role=role,pid=os.getpid(),parent_pid=os.getppid(),raw_SHA256=before,expected_fixture_SHA256=io.sha('data/metadata/E934_owned_fixture.json'),status=status,error=error,result=value))
