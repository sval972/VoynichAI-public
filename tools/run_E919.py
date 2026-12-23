from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E919_io as io
from tools.E919_verify import acquisition
io.permit();io.local(io.BASE+'/run').mkdir(exist_ok=False)
t=io.owned([io.WORKER,'-I','-S','-B','-X','utf8','tools/E919_request.py'],io.BASE+'/run/request',40)
io.write(io.BASE+'/run/request_terminal.json',t)
state='PARTIAL_REQUIRED_REQUEST_ACTOR';source=None;stage=None
if t['child_ended']and t['returncode']==0 and not t['timeout']and io.local(io.BASE+'/run/acquisition.json').exists():
 source=acquisition(io.BASE+'/run',io.RAW,io.BASE+'/run/request_terminal.json')
 if not source['eligible']:state='NOT_READY_SOURCE_ACQUISITION'
 else:
  p=io.owned([io.WORKER,'-I','-S','-B','-X','utf8','tools/E919_pipeline.py'],io.BASE+'/run/work',180)
  io.write(io.BASE+'/run/work_terminal.json',p);state='PARTIAL_REQUIRED_WORK_ACTOR'
  if p['child_ended']and p['returncode']==0 and not p['timeout']and io.local(io.BASE+'/work/summary.json').exists():state=io.read(io.BASE+'/work/summary.json')['state']
io.write(io.BASE+'/run/outcome.json',dict(utc=io.now(),state=state,source=source,request_actor_ended=t['child_ended']))
print('E919 original exact request/conditional pipeline ended; no source body/header/private error displayed.')
