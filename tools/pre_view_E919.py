from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E919_io as io
from tools.E919_verify import acquisition,work
io.permit();io.guard('OP_E919_pipeline_v1');end=io.read(io.BASE+'/run/outcome.json')
source=acquisition(io.BASE+'/run',io.RAW,io.BASE+'/run/request_terminal.json')if end['source']is not None else None
if source and source['eligible']:
 w=work(io.RAW,io.BASE+'/work');assert w['state']==end['state']
else:w=dict(ready=False,state=end['state'],pages=[],all_owned_children_ended=True)
bindings={io.REG:io.sha(io.REG),io.FREEZE:io.sha(io.FREEZE)}
for folder in [io.BASE+'/run',io.BASE+'/work']:
 for p in io.local(folder).rglob('*'):
  if p.is_file():bindings[p.relative_to(R).as_posix()]=io.sha(p.relative_to(R))
if io.local(io.RAW).exists():bindings[io.RAW]=io.sha(io.RAW)
io.write(io.BASE+'/independent_pre_view_audit.json',dict(utc=io.now(),**w,source=source,bindings=bindings))
print('E919 independent pre-view audit retained; readiness not assumed.')
