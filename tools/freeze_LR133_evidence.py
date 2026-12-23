from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR133_identity_policy import decision,first,validate_calls
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
def read(p):return json.loads((R/p).read_text(encoding='utf-8'))
for n in ['preregistration','code_freeze']:
    for p,h in read(f'data/metadata/LR133_{n}.json')['bindings'].items():assert sha(p)==h,p
l=read('literature/notes/LR133/call_and_selection_ledger.json');validate_calls(l['calls'])
assert l['calls'][0]['args']==read('data/metadata/LR133_preregistration.json')['search_arguments'] and first(l['candidates'])==l['selected_candidate_indices']
for c in l['candidates']:assert c['decision']==decision(c)
assert [c['candidate_index'] for c in l['calls'][1:]]==l['selected_candidate_indices']
for a in l['anchors']:assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
paths=sorted(p.relative_to(R).as_posix() for p in (R/'literature/notes/LR133').glob('*.json'))
v=dict(utc=datetime.now(timezone.utc).isoformat(),scope_closed=True,selection=l,bindings={p:sha(p) for p in paths})
with (R/'results/LR133/v1/evidence_freeze.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
x=dict(utc=v['utc'],documentary_development=True,managed_search_calls=1,search_queries=4,record_opens=len(l['calls'])-1,incidental_text=l['incidental_text'],clicks=0,followup_opens=0,ordinary_GETs=0,image_views=0,explicit_OCR=0,protected_body_reads=0,new_native_images=0,rule_argument_evaluation=0,pristine_claim=False)
with (R/'data/metadata/LR133_exposure_log.json').open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
print(json.dumps(dict(frozen=len(paths),selected=l['selected_candidate_indices'],gates=l['gates'])))
