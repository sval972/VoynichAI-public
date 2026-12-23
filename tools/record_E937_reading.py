from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E937_io as io
i=io.read(io.BASE+'/reading/intent.json');assert i['projection_SHA256']==io.sha(io.BASE+'/reading/projection.txt')
io.write(io.BASE+'/reading/return.json',dict(utc=io.now(),status='COMPLETE_WINDOW',intent_SHA256=io.sha(io.BASE+'/reading/intent.json'),projection_SHA256=i['projection_SHA256'],
 projection_scalars=i['projection_scalars'],original_once=True,source_remainder_not_read=True,no_resources_images_labels_or_contact=True))
print('E937 paired original reading COMPLETE_WINDOW once; no remainder/resource followup.')
