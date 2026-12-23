from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E934_io as io
io.permit();io.guard('OP_E934_authorize_call_v1');i=io.read(io.BASE+'/tool_intent.json');assert not io.local(io.BASE+'/raw/0.json').exists()and not io.local(io.BASE+'/retention_failure.json').exists()
assert i['exact_args']==io.read('data/metadata/E934_tool_plan.json')['calls'][0]
print(json.dumps(dict(intent=i,helper_code=io.local('data/metadata/E934_capture_helpers.js.txt').read_text('utf8'))))
