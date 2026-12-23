from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1002_io as io
io.permit();io.guard('OP_E1002_reading_prepare_v1');p=io.BASE+'/reading';i=io.read(p+'/intent.json');v=io.read(p+'/original_tool_return.json');assert v['exit_code']==0 and v['output'].encode('ascii')==io.local(i['path']).read_bytes()and io.sha(i['path'])==i['SHA256']and len(v['output'])==i['ASCII_scalars']<=32768
io.write(p+'/return.json',dict(utc=io.now(),status='COMPLETE',intent_SHA256=io.sha(p+'/intent.json'),original_tool_return_SHA256=io.sha(p+'/original_tool_return.json'),no_unshown_remainder_read=True));print('E1002 original documentary window return COMPLETE, exact tool object retained.')
