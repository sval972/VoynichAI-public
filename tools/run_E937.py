from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E937_io as io
from tools.E844_io import owned,WORKER
from tools.E937_pipeline import extract
io.permit();io.local(io.BASE+'/run').mkdir(exist_ok=False)
t=owned([WORKER,'-I','-S','-B','-X','utf8','tools/E937_request.py'],io.BASE+'/run/request',40);io.write(io.BASE+'/run/request_terminal.json',t)
stage='PARTIAL_REQUIRED_REQUEST_ACTOR'
if t['returncode']==0 and not t['timeout']and t['child_ended']and io.local(io.BASE+'/run/acquisition.json').exists():
 a=io.read(io.BASE+'/run/acquisition.json')
 if not a['success']:stage='NOT_READY_SOURCE_ACQUISITION'
 else:extract(io.RAW,io.BASE+'/extraction');stage='EXTRACTION_ATTEMPTED'
io.write(io.BASE+'/run/outcome.json',dict(utc=io.now(),stage=stage,request_actor_ended=t['child_ended']))
print('E937 original one-request/conditional extraction ended; no source text/private error/header values displayed.')
