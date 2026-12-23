import json
from tools import E864_io as io

def text(a):
 v={k:a[k] for k in ['P0','P1','P2','P3','producer_reference_agree']};p=a['projection']
 if p is None:v['selection']=None
 else:
  v['selection']={k:x for k,x in p.items() if k not in ['qualified_candidates','selected_candidate']};v['selection']['qualified_candidates']=[{k:x for k,x in c.items() if k!='expanded_tags'} for c in p['qualified_candidates']];c=p['selected_candidate'];v['selection']['selected_candidate']=None if c is None else {k:x for k,x in c.items() if k!='expanded_tags'}
 v['limits']='Prospective explicit standard target-tag descriptor selection, exploratory after original LR162/E863negatives. Tag assertions/unique rank are not package bytes, installation/import or full runtime/model/native proof. No URLs followed, target-package imports or source-image/native data. Original LR162negative and E862absence unchanged. Shared JSON/URL/SHA primitives; one observer, no independent security/authorship review. Existing parser-tooling bytes frozen/read-only; E861limits/E856design/E855absences/E847flags retained.';s=json.dumps(v,indent=2,ensure_ascii=True,allow_nan=False)+'\n'
 if not s.isascii() or len(s)>16000:raise ValueError('conservative selector summary cap')
 return s

def record(base,path):
 v=io.read(path);assert set(v)=={'status','note'} and v['status']in ['COMPLETE','PARTIAL','TRUNCATED'] and type(v['note'])is str and 0<len(v['note'])<=3000;io.write(base+'/return.json',dict(utc=io.now(),intent_sha256=io.sha(base+'/intent.json'),input_sha256=io.sha(path),**v))
