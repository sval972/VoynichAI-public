import json
from tools import E862_io as io

def text(a):
 v={k:a[k] for k in ['P0','P1','P2','P3','producer_reference_agree']};v['fixed_selection_audit']=a['projection'];v['limits']='Known retained metadata/fixed failed basename only. No alternative filename/tag list, compatibility, replacement selection, request, package bytes/install/runtime/weights/model/native. Original LR162 negative unchanged. Shared JSON/URL/SHA primitives limit independence, not grammar/security/authorship proof. Nonmatching row conditions not assumed passed; E861limits/E856design/E855absences/E847flags preserved.';s=json.dumps(v,indent=2,ensure_ascii=True,allow_nan=False)+'\n'
 if not s.isascii() or len(s)>10000:raise ValueError('fixed audit summary cap')
 return s

def record(base,path):
 v=io.read(path);assert set(v)=={'status','note'} and v['status']in ['COMPLETE','PARTIAL','TRUNCATED'] and type(v['note'])is str and 0<len(v['note'])<=3000;io.write(base+'/return.json',dict(utc=io.now(),intent_sha256=io.sha(base+'/intent.json'),input_sha256=io.sha(path),**v))
