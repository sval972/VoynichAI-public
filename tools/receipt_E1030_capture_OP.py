from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1030_io as io
io.inputs();io.guard('OP_E1030_call_intent_v1');i=io.read(io.BASE+'/tool_intent.json');assert sorted(p.name for p in io.local(io.BASE+'/raw').iterdir())==['0.json','return_value.json']
# Identity/serialization receipt only; no URI or source-prose scan, no repair.
e=io.read(io.BASE+'/raw/0.json');original=io.read(io.BASE+'/raw/return_value.json');assert e['return_value']==original and e['call_args']==i['exact_args']==io.read(io.SPEC)['call'] and type(e['index'])is int and e['index']==0 and type(e['tool_raised'])is bool
paths=[io.BASE+'/raw/0.json',io.BASE+'/raw/return_value.json','data/metadata/E1030_capture_code.js.txt'];io.write('data/metadata/E1030_captured_source.json',dict(utc=io.now(),tool_intent_SHA256=io.sha(io.BASE+'/tool_intent.json'),freeze_SHA256=io.sha(io.FREEZE),one_logical_invocation_not_wire_count=True,bindings={p:io.sha(p) for p in paths}));print('E1030 original typed return/envelope identity receipt retained; no URI/source prose scanned.')
