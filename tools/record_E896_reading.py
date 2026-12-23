from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now,BASE
i=read(BASE+'/reading/intent.json');v=read('data/metadata/E896_reading_input.json');assert v['status']in ['COMPLETE','PARTIAL','TRUNCATED']and isinstance(v['note'],str)and len(v['note'])<=3000
write(BASE+'/reading/return.json',dict(utc=now(),**v,intent_SHA256=sha(BASE+'/reading/intent.json'),input_SHA256=sha('data/metadata/E896_reading_input.json'),projection_SHA256=i['projection_SHA256']))
print('E896 paired reading return recorded')
