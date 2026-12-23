from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR134_docs_policy import purposes,first,validate
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
def read(p):return json.loads((R/p).read_text(encoding='utf8'))
for n in ['preregistration','code_freeze']:
    for p,h in read(f'data/metadata/LR134_{n}.json')['bindings'].items():assert sha(p)==h,p
l=read('literature/notes/LR134/call_and_selection_ledger.json');validate(l['calls']);assert l['calls'][0]['args']==read('data/metadata/LR134_preregistration.json')['search_arguments']
assert first(l['candidates'])==l['selected_candidate_indices'] and [c['candidate_index'] for c in l['calls'][1:]]==l['selected_candidate_indices']
for c in l['candidates']:assert purposes(c)==c['purposes']
for a in l['anchors']:assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
paths=sorted(p.relative_to(R).as_posix() for p in (R/'literature/notes/LR134').glob('*.json'))
v=dict(utc=datetime.now(timezone.utc).isoformat(),scope_closed=True,selection=l,bindings={p:sha(p) for p in paths})
with (R/'results/LR134/v1/evidence_freeze.json').open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
x=dict(utc=v['utc'],documentary_development=True,search_queries=1,record_opens=len(l['calls'])-1,incidental_text=l['incidental_text'],API_queries=0,ordinary_GETs=0,image_views=0,explicit_OCR=0,protected_body_reads=0,new_native_images=0,pristine_claim=False)
with (R/'data/metadata/LR134_exposure_log.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
print(json.dumps(dict(frozen=len(paths),gates=l['gates'])))
