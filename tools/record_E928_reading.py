from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E928_io as io
i=io.read(io.BASE+'/reading/intent.json');assert i['projection_SHA256']==io.sha(io.BASE+'/reading/projection.txt')
io.write(io.BASE+'/reading/return.json',dict(utc=io.now(),status='COMPLETE',intent_SHA256=io.sha(io.BASE+'/reading/intent.json'),projection_SHA256=i['projection_SHA256'],projection_scalars=i['projection_scalars'],original_once=True,field_whitelist_only=True,no_linkedsource_or_sourcebody_read=True))
print('E928 original metadata/outcome projection COMPLETE once, no linkedsource/body followup.')
