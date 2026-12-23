from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E964_io as io
i=io.read(io.BASE+'/reading/intent.json');assert i['projection_SHA256']==io.sha(i['projection_path'])and i['one_common_window']and i['original_once']
io.write(io.BASE+'/reading/return.json',dict(utc=io.now(),status='COMPLETE_WINDOW',original_once=True,intent_SHA256=io.sha(io.BASE+'/reading/intent.json'),projection_SHA256=i['projection_SHA256'],projection_scalars=i['projection_scalars'],source_window_scalars=i['source_window_scalars'],note='One original common bounded managed-record body fully displayed once; no other source context or payload acquired. Earlier E956 search exposure remains separate and primed.'))
print('E964 original common-body window COMPLETE once; no rerender or source extension.')
