from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E988_io as io
io.permit();io.guard('OP_E988_reading_prepare_v1');folder=io.BASE+'/reading';i=io.read(folder+'/intent.json');r=io.read(folder+'/original_tool_return.json');raw=io.local(i['path']).read_bytes();assert io.sha(i['path'])==i['SHA256']and len(raw)==i['ASCII_scalars']<=4096 and r['exit_code']==0 and r['output'].encode('ascii')==raw
io.write(folder+'/return.json',dict(utc=io.now(),status='COMPLETE',original_tool_return_SHA256=io.sha(folder+'/original_tool_return.json'),intent_SHA256=io.sha(folder+'/intent.json'),ASCII_scalars=len(raw),no_source_text_or_coordinate_listing_read=True))
print('E988 original target metadata view COMPLETE; exact exec return retained, no source or omitted-view replay.')
