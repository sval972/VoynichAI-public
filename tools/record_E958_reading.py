from pathlib import Path
import sys
R = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R))
from tools.E958_io import read,write,sha,now,BASE
i = read(BASE+'/reading/intent.json')
assert i['projection_SHA256'] == sha(BASE+'/reading/projection.txt')
write(BASE+'/reading/return.json',dict(utc=now(),status='COMPLETE_WINDOW',
    intent_SHA256=sha(BASE+'/reading/intent.json'),projection_SHA256=i['projection_SHA256'],
    projection_scalars=i['projection_scalars'],source_window_scalars=i['source_window_scalars'],
    note='Original projection fully displayed once; only the registered first window read, no remainder read and no separate record/PDF/image open request.'))
print('E958 original registered window COMPLETE_WINDOW; no rerender.')
