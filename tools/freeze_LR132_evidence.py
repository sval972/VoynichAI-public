from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR132_trace_policy import classify,first,validate_calls
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
def read(p):return json.loads((R/p).read_text(encoding='utf-8'))
for n in ['preregistration','code_freeze']:
    for p,h in read(f'data/metadata/LR132_{n}.json')['bindings'].items():assert sha(p)==h,p
reg=read('data/metadata/LR132_preregistration.json');ledger=read('literature/notes/LR132/call_and_selection_ledger.json');calls=ledger['calls'];validate_calls(calls)
assert calls[0]['args']==reg['search_arguments'] and first(ledger['candidates'],reg['excluded_closed_urls'])==ledger['selected_candidate_indices']
assert [c['candidate_index'] for c in calls if c['kind']=='record']==ledger['selected_candidate_indices']
for c in ledger['candidates']:assert c['decision']==classify(c,reg['excluded_closed_urls'])
for a in ledger['anchors']:assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
paths=sorted(p.relative_to(R).as_posix() for p in (R/'literature/notes/LR132').glob('*.json'))
v=dict(utc=datetime.now(timezone.utc).isoformat(),scope_closed=True,selection=ledger,bindings={p:sha(p) for p in paths},metadata_only_no_original_rule_or_collation_certification=True)
with (R/'results/LR132/v1/evidence_freeze.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
x=dict(utc=v['utc'],documentary_development=True,managed_search_calls=1,search_queries=4,record_opens=sum(c['kind']=='record' for c in calls),route_opens=sum(c['kind']=='route' for c in calls),incidental_text=ledger['incidental_text'],ordinary_GETs=0,image_views=0,explicit_OCR=0,rule_body_evaluation=0,protected_body_reads=0,new_native_images=0,pristine_claim=False,old_failed_routes_not_retried=True)
with (R/'data/metadata/LR132_exposure_log.json').open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
print(json.dumps(dict(frozen=len(paths),selected=ledger['selected_candidate_indices'],gates=ledger['gates'])))
