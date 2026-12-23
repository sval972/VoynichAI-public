from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1041_io as io
io.inputs();g=io.guard('OP_E1041_call_intent_v1');i=io.read(io.BASE+'/tool_intent.json');assert i['creator_pid']==g['worker_pid'] and i['exact_args']==io.read(io.SPEC)['call'] and i['source_spec_SHA256']==io.sha(io.SPEC) and i['freeze_SHA256']==io.sha(io.FREEZE) and i['capture_code_SHA256']==io.sha('data/metadata/E1041_capture_code.js.txt') and i['prospective_call_index']==0 and list(io.local(io.BASE+'/raw').iterdir())==[]
print('E1041 completed exclusive intent/capture hashes/empty raw directory verified; sole invocation may proceed.')
