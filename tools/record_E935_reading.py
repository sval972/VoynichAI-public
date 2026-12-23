from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E935_io as io
i=io.read(io.BASE+'/reading/intent.json');assert io.sha(io.BASE+'/reading/projection.txt')==i['projection_SHA256'];io.write(io.BASE+'/reading/return.json',dict(utc=io.now(),status='COMPLETE_METADATA_PROJECTION',intent_SHA256=io.sha(io.BASE+'/reading/intent.json'),projection_SHA256=i['projection_SHA256'],projection_scalars=i['projection_scalars'],original_once=True,no_image_emitted=True));print('E935 originalmetadata read once.')
