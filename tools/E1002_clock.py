from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1002_io as io
io.permit();g=io.guard('OP_E1002_authorize_call_v1');i=io.read(io.BASE+'/tool_intent.json');assert i['creator_pid']==g['worker_pid']and i['exact_args']==io.read(io.SOURCE)['call']and i['capture_code_SHA256']==io.sha('data/metadata/E1002_capture_code.js.txt');print(io.now())
