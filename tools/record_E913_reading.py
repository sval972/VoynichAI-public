from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E913_io as io
i=io.read(io.BASE+'/reading/intent.json');assert i['projection_SHA256']==io.sha(io.BASE+'/reading/projection.txt')
io.write(io.BASE+'/reading/return.json',dict(utc=io.now(),status='COMPLETE',intent_SHA256=io.sha(io.BASE+'/reading/intent.json'),
 projection_SHA256=i['projection_SHA256'],scalars=i['scalars'],
 note='Original authored metadata projection fully displayed once; no raw HTML/header/error or asset/example body manually displayed.'))
print('E913 original bounded metadata projection COMPLETE, no rerender.')
