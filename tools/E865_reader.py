import json
from tools import E865_io as io

def text(a):
 v={k:a[k] for k in ['P0','P1','P2','P3','actual_GETs_started','native_hash_children_started','entity_bytes','unrequested','prediction_all_six_exact']};v['files']=[dict(index=i,**{k:x[k] for k in ['P0','P1','result']}) for i,x in enumerate(a['items'])];v['limits']='Exact six prospective wheel byte identities only, nominal ZIPsignature, no archive contents/metadata/license/code parse, extraction/installation/target imports/weights/model/native. Source hashes not signed authorship/security evidence; shared hardware/OS limits independent hashes. Five LR162 descriptors plus new E864descriptor; original LR162/E863negatives/E862absence/E861limits/E856design/E855absences/E847flags preserved.';s=json.dumps(v,indent=2,ensure_ascii=True,allow_nan=False)+'\n'
 if not s.isascii() or len(s)>12000:raise ValueError('six byte identity summary cap')
 return s

def record(base,path):
 v=io.read(path);assert set(v)=={'status','note'} and v['status']in ['COMPLETE','PARTIAL','TRUNCATED'] and type(v['note'])is str and 0<len(v['note'])<=3000;io.write(base+'/return.json',dict(utc=io.now(),intent_sha256=io.sha(base+'/intent.json'),input_sha256=io.sha(path),**v))
