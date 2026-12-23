import json
from tools import E860_io as io

def text(a):
 v={k:a[k] for k in ['P0','P1','P2','P3','producer_reference_agree']};v['assets']=a['projection'];v['limits']='Two fixed software assets only. No merge words displayed, tokenizer execution, prompt/native tokenization, package install/import, runtime/weights/model/native admission. Shared zlib-JSON-SHA primitives; not security/authorship/compatibility proof. E855partial/E856design/E858licenseconflict/E859limits/E847flags retained.';s=json.dumps(v,indent=2,ensure_ascii=True,allow_nan=False)+'\n'
 if not s.isascii() or len(s)>10000:raise ValueError('asset projection cap')
 return s

def record(base,path):
 v=io.read(path);assert set(v)=={'status','note'} and v['status']in ['COMPLETE','PARTIAL','TRUNCATED'] and type(v['note'])is str and 0<len(v['note'])<=3000;io.write(base+'/return.json',dict(utc=io.now(),intent_sha256=io.sha(base+'/intent.json'),input_sha256=io.sha(path),**v))
