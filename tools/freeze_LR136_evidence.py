from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR136_link_policy import validate
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
def read(p):return json.loads((R/p).read_text(encoding='utf8'))
for n in ['preregistration','code_freeze']:
    for p,h in read(f'data/metadata/LR136_{n}.json')['bindings'].items():assert sha(p)==h,p
l=read('literature/notes/LR136/call_and_selection_ledger.json');validate(l['calls'],read('data/metadata/LR136_preregistration.json')['initial_arguments'])
for a in l['anchors']:assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
paths=sorted(p.relative_to(R).as_posix() for p in (R/'literature/notes/LR136').glob('*.json'))
v=dict(utc=datetime.now(timezone.utc).isoformat(),scope_closed=True,selection=l,bindings={p:sha(p) for p in paths})
with (R/'results/LR136/v1/evidence_freeze.json').open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
x=dict(utc=v['utc'],documentary_development=True,managed_actions=len(l['calls']),incidental_text=l['incidental_text'],search_queries=0,API_queries=0,ordinary_GETs=0,image_views=0,explicit_OCR=0,protected_body_reads=0,new_native_images=0,pristine_claim=False)
with (R/'data/metadata/LR136_exposure_log.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
print(json.dumps(dict(frozen=len(paths),gates=l['gates'])))
