from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E919_io as io
i=io.read(io.BASE+'/outcome_reading/intent.json');assert i['projection_SHA256']==io.sha(io.BASE+'/outcome_reading/projection.txt')
io.write(io.BASE+'/outcome_reading/return.json',dict(utc=io.now(),status='COMPLETE',intent_SHA256=io.sha(io.BASE+'/outcome_reading/intent.json'),projection_SHA256=i['projection_SHA256'],
 projection_scalars=i['projection_scalars'],original_once=True,no_source_body_header_private_error_or_page_view=True))
print('E919 original non-view outcome COMPLETE once.')
