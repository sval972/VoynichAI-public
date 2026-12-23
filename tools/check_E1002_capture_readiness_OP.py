from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1002_io as io
io.permit();g=io.guard('OP_E1002_authorize_call_v1');i=io.read(io.BASE+'/tool_intent.json');assert i['creator_pid']==g['worker_pid']and i['capture_code_SHA256']==io.sha('data/metadata/E1002_capture_code.js.txt')and i['exact_args']==io.read(io.SOURCE)['call']
assert not io.local(io.BASE+'/raw/0.json').exists()and not io.local(io.BASE+'/raw/return_value.json').exists()and not io.local(io.BASE+'/run').exists()
print(json.dumps(dict(status='READY_FOR_SOLE_MANAGED_CALL',capture_code_SHA256=i['capture_code_SHA256'],intent_SHA256=io.sha(io.BASE+'/tool_intent.json'),authorize_guard_SHA256=io.sha('logs/storage_resume_2026_10_03/OP_E1002_authorize_call_v1_guard.json'))))
