from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E985_io as io
io.permit();io.guard('OP_E985_reading_prepare_v1');i=io.read(io.BASE+'/reading/intent.json');root=io.read(io.SOURCE)['actual_local_only_root'];retpath=root+'/original_tool_return.json';r=io.read(retpath);raw=io.local(i['projection_path']).read_bytes()
assert io.sha(i['projection_path'])==i['projection_SHA256']and len(raw)==i['projection_ASCII_scalars']<=8192 and r['exit_code']==0 and r['output'].encode('ascii')==raw
io.write(io.BASE+'/reading/return.json',dict(utc=io.now(),status='COMPLETE',original_tool_return_path=retpath,original_tool_return_SHA256=io.sha(retpath),intent_SHA256=io.sha(io.BASE+'/reading/intent.json'),projection_ASCII_scalars=len(raw),source_window_present=i['source_window_present'],actual_raw_view_and_return_local_only=True,no_raw_source_in_tracked_return=True))
print('E985 original private fixed-window reading COMPLETE; exact raw tool return stays ignored and hash-bound.')
