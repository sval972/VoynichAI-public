import json
from tools import E855_io as io
def text(a):
 d=a['design'];v={k:a[k] for k in ['P0','P1','P2','P3','canonical_design_sha256']}
 v['items']=d['items'] if d else None;v['prospective_input_count']=d['prospective_input_count'] if d else None;v['prospective_primary_gate']=d['prospective_primary_gate'] if d else None;v['remaining_readiness']=d['remaining_readiness'] if d else None;v['scientific_limits']=d['scientific_limits'] if d else None
 v['limits']='Metadata/design only; no new pixel decoding/viewing/transform/weights/install/model scores or native admission. Prompts and variants are prospective. E853negative preserved/E854exploratory; all4publicimages previouslyexposed/samebook/notpristine. Image364fidelity and modern taxonomy/pretrainingoverlapUNKNOWN.'
 s=json.dumps(v,indent=2,ensure_ascii=True,allow_nan=False)+'\n'
 if not s.isascii() or len(s)>12000:raise ValueError('summary cap')
 return s
def record(base,path):
 v=io.read(path);assert set(v)=={'status','note'} and v['status']in ['COMPLETE','PARTIAL','TRUNCATED'] and type(v['note'])is str and 0<len(v['note'])<=2000;io.write(base+'/return.json',dict(utc=io.now(),intent_sha256=io.sha(base+'/intent.json'),input_sha256=io.sha(path),**v))
