from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR131_catalogue_policy import classify,first_candidates,budgets
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
def read(p):return json.loads((R/p).read_text(encoding='utf-8'))
for n in ['preregistration','code_freeze']:
    for p,h in read(f'data/metadata/LR131_{n}.json')['bindings'].items():assert sha(p)==h,p
ledger=read('literature/notes/LR131/call_and_selection_ledger.json');candidates=ledger['candidates'];calls=ledger['calls'];budgets(calls)
assert calls[0]['args']==read('data/metadata/LR131_preregistration.json')['search_arguments']
selected=first_candidates(candidates);assert selected==ledger['selected_candidate_indices']
assert [c['candidate_index'] for c in calls if c['kind']=='record']==selected
for c in candidates:assert c['decision']==classify(c)
for anchor in ledger['anchors']:
    text=read(anchor['source'])['result'];assert text[anchor['start']:anchor['end']]==anchor['literal']
paths=sorted(p.relative_to(R).as_posix() for p in (R/'literature/notes/LR131').glob('*.json'))
v=dict(utc=datetime.now(timezone.utc).isoformat(),scope_closed=True,selection=ledger,source_roles='Metadata and delivery leads only; not original rule reading or printed digit certification',bindings={p:sha(p) for p in paths})
with (R/'results/LR131/v1/evidence_freeze.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
exposure=dict(utc=v['utc'],documentary_development=True,search_queries=3,managed_search_calls=1,record_opens=sum(c['kind']=='record' for c in calls),followup_opens=sum(c['kind']=='followup' for c in calls),incidental_text=ledger['incidental_text'],ordinary_GETs=0,image_views=0,explicit_OCR=0,rule_body_evaluation=0,new_native_images=0,protected_body_reads=0,pristine_claim=False,closed_routes_not_retried=True)
with (R/'data/metadata/LR131_exposure_log.json').open('x',encoding='utf-8') as f:json.dump(exposure,f,indent=2);f.write('\n')
print(json.dumps(dict(frozen=len(paths),selected=selected,gates=ledger['gates'])))
