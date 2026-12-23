"""Separate first-candidate/argument/time/hash/anchor/budget reconstruction."""
from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR131_catalogue_reference import reference_classify,reference_first
def read(p):return json.loads((R/p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def stamp(s):return datetime.fromisoformat(s.replace(' UTC','+00:00'))
b={}
for n in ['preregistration','code_freeze']:
    for p,h in read(f'data/metadata/LR131_{n}.json')['bindings'].items():assert sha(p)==h,p;b[p]=h
reg=read('data/metadata/LR131_preregistration.json');q=read('results/LR131/v1/qualification.json');e=read('results/LR131/v1/evidence_freeze.json');ledger=read('literature/notes/LR131/call_and_selection_ledger.json')
assert ledger==e['selection'] and e['scope_closed']
for p,h in e['bindings'].items():assert sha(p)==h,p;b[p]=h
assert q['status']=='PASS' and len(q['eligibility_fixtures'])==20 and q['budget_negative']==6
for f in q['eligibility_fixtures']:assert reference_classify(f['candidate'])==f['producer']==f['independent'] and f['expected']==f['producer']['status']
assert reference_first(q['first_selection_fixture']['candidates'])==q['first_selection_fixture']['expected']
candidates=ledger['candidates'];calls=ledger['calls'];assert reference_first(candidates)==ledger['selected_candidate_indices']
previous_end=-1
for c in candidates:
    assert c['decision']==reference_classify(c)
    s=read(c['source_note'])['result'];assert s[c['excerpt_start']:c['excerpt_end']]==c['excerpt'] and c['url'] in c['excerpt']
    assert c['excerpt_start']>=previous_end;previous_end=c['excerpt_end']
assert len(calls)>=1 and calls[0]['kind']=='search' and calls[0]['args']==reg['search_arguments']
assert sum(c['kind']=='search' for c in calls)==1 and sum(c['kind']=='record' for c in calls)<=3 and sum(c['kind']=='followup' for c in calls)<=3
assert [c['candidate_index'] for c in calls if c['kind']=='record']==ledger['selected_candidate_indices']
seen=set();parents=set();prev=stamp(read('data/metadata/LR131_code_freeze.json')['utc'])
for i,c in enumerate(calls):
    intent=read(c['intent']);ret=read(c['return']);assert intent['args']==ret['args']==c['args'] and intent['kind']==c['kind']
    assert prev<stamp(intent['utc'])<=stamp(ret['utc'])<stamp(e['utc']);prev=stamp(ret['utc'])
    if c['kind']=='search':assert set(c['args'])=={'search_query','response_length'}
    else:
        assert set(c['args'])=={'open','response_length'} and len(c['args']['open'])==1 and set(c['args']['open'][0])=={'ref_id'}
        if c['kind']=='record':
            k=c['candidate_index'];assert c['args']['open'][0]['ref_id']==candidates[k]['url']
            domain=candidates[k]['decision']['domain'];assert domain not in seen;seen.add(domain)
        else:
            p=c['parent_call_index'];assert type(p) is int and 0<=p<i and calls[p]['kind']=='record' and p not in parents;parents.add(p)
            a=c['literal_pointer'];s=read(a['source'])['result'];assert s[a['start']:a['end']]==a['literal']==c['args']['open'][0]['ref_id']
    assert isinstance(ret['result'],str) and ret['result']
for a in ledger['anchors']:assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
assert all(c['kind'] in ['search','record','followup'] for c in calls)
assert ledger['no_source_bytes_admitted'] and ledger['no_historical_rule_claim'] and ledger['gates']['P3']=='57_VS_67_UNRESOLVED_PRINTED_DIGIT_NOT_VIEWED'
x=read('data/metadata/LR131_exposure_log.json');assert x['search_queries']==3 and x['managed_search_calls']==1 and not x['pristine_claim'] and x['closed_routes_not_retried']
assert all(x[k]==0 for k in ['ordinary_GETs','image_views','explicit_OCR','rule_body_evaluation','new_native_images','protected_body_reads'])
for tag in ['registration','qualification','code_freeze','search_prepare','evidence_freeze']:
    g=read(f'logs/storage_resume_2026_10_03/LR131_{tag}_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS_SCOPED_RECORD_PROVENANCE',gates=ledger['gates'],checked_bindings=len(b),candidate_count=len(candidates),selected=ledger['selected_candidate_indices'],anchors=len(ledger['anchors']),managed_calls=len(calls),scope_closed=True,producer_imports=False,external_peer_review=False,limits='Literal eligibility/order/arguments/time/budget/hash/anchor checks; source descriptions and manual roles remain same-agent metadata judgments, no original printed digit/rule/collation certification.')
with (R/'results/LR131/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps(v))
