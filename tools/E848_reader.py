import json
from tools import E848_io as io
def text(value):
 s=json.dumps(dict(scope='E848_OFFLINE_DIAGNOSIS_EXPLORATORY_CHANGED_RULE_LR156_UNCHANGED',**value),indent=2,ensure_ascii=True,allow_nan=False)+'\n'
 if not s.isascii() or len(s)>8192:raise ValueError('bounded projection')
 return s
def record(base,path):
 v=io.read(path);assert set(v)=={'status','note'} and v['status'] in ['COMPLETE','PARTIAL','TRUNCATED'] and type(v['note'])is str and 0<len(v['note'])<=2000
 io.write(base+'/return.json',dict(utc=io.now(),intent_sha256=io.sha(base+'/intent.json'),input_sha256=io.sha(path),**v))
