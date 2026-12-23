from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
def read(p):return json.loads((R/p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
r=read('data/metadata/LR129_preregistration.json')
for p,h in r['bindings'].items():assert sha(p)==h,p
a=r['lead'];assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
paths=['literature/notes/LR129/01_choice1.json','literature/notes/LR129/02_open1.json'];c,n=map(read,paths);assert c['args']==n['args']
s=n['result'];literal='(400) Timeout fetching';i=s.index(literal)
out=R/'results/LR129/v1';out.mkdir(parents=True,exist_ok=False)
v=dict(utc=datetime.now(timezone.utc).isoformat(),P1='NOT_READY_OPENED_METADATA',P2='NOT_READY_LITERAL_COPY_ROUTE',opens_clicks=1,unused_action_budget=1,no_second_link_without_record=True,scope_closed=True,anchors=[dict(source=paths[1],start=i,end=i+len(literal),literal=literal)],failed_record_not_cached_snippet=True,bindings={p:sha(p) for p in paths})
with (out/'evidence_freeze.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
with (R/'data/metadata/LR129_exposure_log.json').open('x',encoding='utf-8') as f:json.dump(dict(utc=v['utc'],documentary_development=True,managed_opens=1,searches=0,finds=0,ordinary_GETs=0,views=0,OCR_explicit_text_extraction=0,book_bytes_admitted=False,native_DCS_CATMuS_protected_body_reads=0,new_native_images=0,pristine_evaluation_claimed=False),f,indent=2);f.write('\n')
print(json.dumps(dict(frozen=True,opens=1,anchors=1)))
