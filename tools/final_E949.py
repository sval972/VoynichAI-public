from pathlib import Path
import sys
from datetime import datetime
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E949_io as io
from tools.E949_driver import run
io.permit();g=io.guard('OP_E949_authorize_call_v1');i=io.read(io.BASE+'/tool_intent.json');plan=io.read('data/metadata/E949_tool_plan.json')
assert i['exact_args']==plan['calls'][0]and i['tool_plan_SHA256']==io.sha('data/metadata/E949_tool_plan.json')
source=io.BASE+'/raw/0.json';assert sorted(p.name for p in io.local(io.BASE+'/raw').iterdir())==['0.json']
e=io.read(source);assert e['call_args']==i['exact_args']and datetime.fromisoformat(e['started_utc'].replace('Z','+00:00'))>datetime.fromisoformat(g['finished_utc'])
run(source,io.BASE+'/run',io.BASE+'/independent_audit.json')
print('E949 original independent window/literal final retained; no source text displayed.')
