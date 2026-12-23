from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR132_trace_reference import classify_reference,first_reference,link_reference
def read(p):return json.loads((R/p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def stamp(s):return datetime.fromisoformat(s.replace(' UTC','+00:00'))
b={}
for n in ['preregistration','code_freeze']:
    for p,h in read(f'data/metadata/LR132_{n}.json')['bindings'].items():assert sha(p)==h,p;b[p]=h
reg=read('data/metadata/LR132_preregistration.json');q=read('results/LR132/v1/qualification.json');e=read('results/LR132/v1/evidence_freeze.json');l=read('literature/notes/LR132/call_and_selection_ledger.json');assert e['scope_closed'] and e['selection']==l
for p,h in e['bindings'].items():assert sha(p)==h,p;b[p]=h
assert q['status']=='PASS' and len(q['eligibility_fixtures'])==20 and q['navigation_negative']==11
for f in q['eligibility_fixtures']:assert classify_reference(f['candidate'],reg['excluded_closed_urls'])==f['producer']==f['independent']
assert first_reference(q['selection']['candidates'],reg['excluded_closed_urls'])==q['selection']['expected']
assert link_reference(q['link_fixtures']['links'])==2 and link_reference(q['link_fixtures']['links'][:2]) is None
cs=l['candidates'];calls=l['calls'];assert first_reference(cs,reg['excluded_closed_urls'])==l['selected_candidate_indices']
last=-1
for c in cs:
    assert c['decision']==classify_reference(c,reg['excluded_closed_urls'])
    s=read(c['source_note'])['result'];assert s[c['excerpt_start']:c['excerpt_end']]==c['excerpt'] and c['title'] in c['excerpt'] and c['url'] in c['excerpt']
    assert c['excerpt_start']>=last;last=c['excerpt_end']
assert calls[0]['kind']=='search' and calls[0]['args']==reg['search_arguments'] and sum(c['kind']=='search' for c in calls)==1
assert sum(c['kind']=='record' for c in calls)<=3 and sum(c['kind']=='route' for c in calls)<=6 and all(c['kind'] in ['search','record','route'] for c in calls)
assert [c['candidate_index'] for c in calls if c['kind']=='record']==l['selected_candidate_indices']
previous=stamp(read('data/metadata/LR132_code_freeze.json')['utc']);platforms=set();followed=set()
for i,c in enumerate(calls):
    intent=read(c['intent']);ret=read(c['return']);assert intent['args']==ret['args']==c['args'] and intent['kind']==c['kind']
    assert previous<stamp(intent['utc'])<=stamp(ret['utc'])<stamp(e['utc']);previous=stamp(ret['utc'])
    assert isinstance(ret['result'],str) and ret['result']
    if i:
        assert set(c['args'])=={'open','response_length'} and len(c['args']['open'])==1 and set(c['args']['open'][0])=={'ref_id'}
        if c['kind']=='record':
            selected=cs[c['candidate_index']];assert c['args']['open'][0]['ref_id']==selected['url'] and selected['decision']['domain'] not in platforms;platforms.add(selected['decision']['domain'])
        else:
            p=c['parent_call_index'];root=c['root_record_call_index'];assert 0<=root<i and 0<=p<i and c['hop'] in [1,2] and calls[root]['kind']=='record' and p not in followed
            parent=calls[p];assert parent['status'] in ['ADMITTED_METADATA','ADMITTED_LITERAL_ROUTE']
            if c['hop']==1:assert p==root
            else:assert parent['kind']=='route' and parent['hop']==1 and parent['root_record_call_index']==root
            j=link_reference(parent['links']);assert j is not None and j==c['selected_link_index'] and parent['links'][j]['url']==c['args']['open'][0]['ref_id'];followed.add(p)
            for a in [parent['links'][j]['url_anchor'],parent['links'][j]['label_anchor']]:assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
    for a in c.get('metadata_anchors',[]):assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
for a in l['anchors']:assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
assert l['no_source_bytes_admitted'] and l['no_historical_rule_claim'] and l['gates']['P3']=='57_VS_67_UNRESOLVED_PRINTED_DIGIT_NOT_VIEWED'
x=read('data/metadata/LR132_exposure_log.json');assert x['search_queries']==4 and x['managed_search_calls']==1 and not x['pristine_claim'] and x['old_failed_routes_not_retried']
assert all(x[k]==0 for k in ['ordinary_GETs','image_views','explicit_OCR','rule_body_evaluation','protected_body_reads','new_native_images'])
for tag in ['registration','qualification','code_freeze','search_prepare','evidence_freeze']:
    g=read(f'logs/storage_resume_2026_10_03/LR132_{tag}_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS_SCOPED_RECORD_PROVENANCE',gates=l['gates'],checked_bindings=len(b),candidates=len(cs),selected=l['selected_candidate_indices'],managed_calls=len(calls),anchors=len(l['anchors']),scope_closed=True,producer_imports=False,external_peer_review=False,limits='Exact source/first-selection/arguments/order/hop-budget/anchor/hash checks; same-agent metadata roles, not independent bibliographic/historical/rule/printed-digit certification.')
with (R/'results/LR132/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps(v))
