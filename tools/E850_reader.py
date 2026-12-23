import json
from tools import E850_io as io
def text(a):
 v={k:a[k] for k in ['P0','P1','P2','P3','GET_intents_started','verified_GETs_in_completed_assets','assets_started']};v['assets']=[{k:x[k] for k in ['asset','ready','reason','actual_bytes','actual_hashes','hop_metadata','byte_edition']} for x in a['analyses']];v['limits']='Declared-file byte identity and nominal signatures only; no PDF/XML parse, body/pixel review, physical edition, plant, label, model or native admission. Date1787-vsVol3published1790 unresolved; signed query URLs retained privately in raw receipts, not displayed.'
 s=json.dumps(v,indent=2,ensure_ascii=True,allow_nan=False)+'\n'
 if not s.isascii() or len(s)>8192:raise ValueError('metadata display cap')
 return s
def record(base,path):
 v=io.read(path);assert set(v)=={'status','note'} and v['status']in ['COMPLETE','PARTIAL','TRUNCATED'] and type(v['note'])is str and 0<len(v['note'])<=2000
 io.write(base+'/return.json',dict(utc=io.now(),intent_sha256=io.sha(base+'/intent.json'),input_sha256=io.sha(path),**v))
