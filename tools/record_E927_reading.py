from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E927_io as io
i=io.read(io.BASE+'/reading/intent.json');assert i['projection_SHA256']==io.sha(io.BASE+'/reading/projection.txt')
io.write(io.BASE+'/reading/return.json',dict(utc=io.now(),status='COMPLETE_WINDOW',intent_SHA256=io.sha(io.BASE+'/reading/intent.json'),projection_SHA256=i['projection_SHA256'],projection_scalars=i['projection_scalars'],source_window_scalars=i['source_window_scalars'],no_remainder_or_followup=True,original_once=True))
print('E927 original bounded managed-text projection COMPLETE_WINDOW once, no followups.')
