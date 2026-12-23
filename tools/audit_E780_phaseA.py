"""Separate preparation-only record audit; actual-data audit is frozen later."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
def read(p):return json.loads((R/p).read_text(encoding='utf8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def stamp(s):return datetime.fromisoformat(s.replace(' UTC','+00:00'))
def independent_plan(calls,initial):
    if not calls or len(calls)>3 or calls[0]['args']!=initial or calls[0]['kind']!='candidate':return False
    for i,c in enumerate(calls):
        if c['actual_API_query'] or set(c['args']) not in [{'open','response_length'},{'click','response_length'}]:return False
        if len(c['args'].get('open',c['args'].get('click',[])))!=1:return False
        if i:
            p=c['parent_call_index']
            if type(p) is not int or p<0 or p>=i or c['kind']!='documentation':return False
            parent=calls[p]
            if parent['identity_admitted'] is not True or parent['parameters_documented'] is True:return False
            used=[c2['link_index'] for c2 in calls[1:i] if c2['parent_call_index']==p]
            target=None
            for j,l in enumerate(parent['links']):
                if l['documentation_link'] and not l['data_request'] and j not in used:target=j;break
            if target is None or c['link_index']!=target or c['args']!=parent['links'][target]['args']:return False
    return True
def main():
    b={}
    for n in ['preregistration','phaseA_code_freeze']:
        for p,h in read(f'data/metadata/E780_{n}.json')['bindings'].items():assert sha(p)==h,p;b[p]=h
    reg=read('data/metadata/E780_preregistration.json');q=read('results/E780/v1/phaseA_qualification.json');e=read('results/E780/v1/phaseA_evidence_freeze.json');l=read('literature/notes/E780/phaseA_ledger.json');assert e['selection']==l and e['preparation_closed']
    for p,h in e['bindings'].items():assert sha(p)==h,p;b[p]=h
    assert q['status']=='PASS' and q['source_free_invalid_plans']==7
    assert independent_plan(q['valid_plan'],reg['phase_A_initial_arguments']) and all(not independent_plan(p,reg['phase_A_initial_arguments']) for p in q['invalid_plans'])
    calls=l['calls'];assert independent_plan(calls,reg['phase_A_initial_arguments'])
    previous=stamp(read('data/metadata/E780_phaseA_code_freeze.json')['utc'])
    for c in calls:
        intent=read(c['intent']);ret=read(c['return']);assert c['args']==intent['args']==ret['args'] and c['kind']==intent['kind'] and previous<stamp(intent['utc'])<=stamp(ret['utc'])<stamp(e['utc']);previous=stamp(ret['utc'])
        for link in c['links']:
            for a in link['anchors']:assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
    for a in l['anchors']:assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
    assert l['actual_API_queries']==l['ordinary_GETs']==l['image_views']==0 and l['documentation_only'] and l['candidate_was_unverified_route_hypothesis']
    for tag in ['registration_v1','phaseA_qualification_v1','phaseA_freeze_v1','phaseA_prepare_v1','phaseA_evidence_v1']:
        g=read(f'logs/storage_resume_2026_10_03/E780_{tag}_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    result=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_PREPARATION_RECORD_ONLY',data_requests=0,phaseA_ready=l['phaseA_ready'],phaseB_executed=False,checked_bindings=len(b),managed_actions=len(calls),anchors=len(l['anchors']),producer_imports=False,external_peer_review=False,limits='Documentation/source/args/order/budget/hash/anchor audit; API behavior and historical source readiness not tested')
    with (R/'results/E780/v1/phaseA_independent_audit.json').open('x',encoding='utf8') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result))
if __name__=='__main__':main()
