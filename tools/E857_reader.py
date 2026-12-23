import json
from tools import E857_io as io
def text(a):
 v={k:a[k] for k in ['P0','P1','P2','P3','actual_GETs_started','native_hash_children_started','result']};v['limits']='Exact declared wheel bytes/nominalZIPsignature only. No ZIPdirectory/content/code/license/tokenizer parse, extraction/install/model/native. Proposed2.24.0notauthorspin/latest/compatibilityclaim; publishedchecksumnotindependentauthorship/safetyoracle. E856designonly/E855partial/E853negative/E854exploratory/E847flags unchanged.'
 s=json.dumps(v,indent=2,ensure_ascii=True,allow_nan=False)+'\n'
 if not s.isascii() or len(s)>8000:raise ValueError('byteidentitysummarycap')
 return s
def record(base,path):
 v=io.read(path);assert set(v)=={'status','note'} and v['status']in ['COMPLETE','PARTIAL','TRUNCATED'] and type(v['note'])is str and 0<len(v['note'])<=2000;io.write(base+'/return.json',dict(utc=io.now(),intent_sha256=io.sha(base+'/intent.json'),input_sha256=io.sha(path),**v))
