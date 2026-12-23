from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
B='results/E897/v1';i=read(B+'/reading/intent.json');v=read('data/metadata/E897_reading_input.json');assert v['status']in ['COMPLETE_WINDOW','PARTIAL','TRUNCATED']and isinstance(v['note'],str)and len(v['note'])<=3000
write(B+'/reading/return.json',dict(utc=now(),**v,intent_SHA256=sha(B+'/reading/intent.json'),input_SHA256=sha('data/metadata/E897_reading_input.json'),projection_SHA256=i['projection_SHA256']))
print('E897 paired documentary-window reading return recorded')
