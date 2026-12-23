from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
def reference_purposes(label):
    s=' '.join(label.lower().split());p=[]
    if s.find('search')>=0 and (s.find('api')>=0 or s.find('documentation')>=0):p+=['search']
    if s.find('metadata')>=0 and s.find('write')<0 and s.find('modify')<0 and (s.find('read')>=0 or s in ('metadata api','metadata apis')):p+=['metadata']
    return p
def reference_first(links):
    chosen=[];covered=[];pointers=[]
    for i,l in enumerate(links):
        p=reference_purposes(l['label']);new=[x for x in p if x not in covered]
        if l['documentation_link'] and new:
            covered+=new
            if not any(l['args']==x for x in pointers):chosen.append(i);pointers.append(l['args'])
    return chosen
def read(p):return json.loads((R/p).read_text(encoding='utf8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def stamp(s):return datetime.fromisoformat(s.replace(' UTC','+00:00'))
def main():
    b={}
    for n in ['preregistration','code_freeze']:
        for p,h in read(f'data/metadata/LR135_{n}.json')['bindings'].items():assert sha(p)==h,p;b[p]=h
    reg=read('data/metadata/LR135_preregistration.json');q=read('results/LR135/v1/qualification.json');e=read('results/LR135/v1/evidence_freeze.json');l=read('literature/notes/LR135/call_and_selection_ledger.json');assert e['selection']==l and e['scope_closed']
    for p,h in e['bindings'].items():assert sha(p)==h,p;b[p]=h
    assert q['status']=='PASS' and len(q['label_fixtures'])==8 and q['invalid_plans']==5
    for f in q['label_fixtures']:assert reference_purposes(f['label'])==f['expected']==f['producer']==f['independent']
    assert reference_first(q['link_selection']['links'])==q['link_selection']['expected']
    links=l['links'];calls=l['calls'];selected=reference_first(links) if l['portal_admitted'] else []
    assert [c['link_index'] for c in calls[1:]]==selected and 1<=len(calls)<=3 and calls[0]['kind']=='portal' and calls[0]['args']==reg['initial_arguments']
    previous=stamp(read('data/metadata/LR135_code_freeze.json')['utc'])
    for index,c in enumerate(calls):
        intent=read(c['intent']);ret=read(c['return']);assert c['kind']==intent['kind'] and c['args']==intent['args']==ret['args']
        assert previous<stamp(intent['utc'])<=stamp(ret['utc'])<stamp(e['utc']);previous=stamp(ret['utc'])
        if index:
            link=links[c['link_index']];assert c['kind']=='child' and c['args']==link['args']
            assert set(c['args']) in [{'open','response_length'},{'click','response_length'}]
            for a in link['anchors']:assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
    last=-1
    for link in links:
        a=link['anchors'][0];assert a['start']>=last;last=a['start'];assert link['label'] in a['literal']
    for a in l['anchors']:assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
    assert l['candidate_origin_not_previously_observed_source'] and l['actual_catalogue_queries']==0 and l['documentation_only'] and l['no_original_work_or_rules_admitted']
    x=read('data/metadata/LR135_exposure_log.json');assert x['managed_actions']==len(calls) and not x['pristine_claim'] and all(x[k]==0 for k in ['search_queries','API_queries','ordinary_GETs','image_views','explicit_OCR','protected_body_reads','new_native_images'])
    for tag in ['registration','qualification','code_freeze','portal_prepare','evidence_freeze']:
        g=read(f'logs/storage_resume_2026_10_03/LR135_{tag}_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS_SCOPED_DOCUMENT_RECORD_PROVENANCE',gates=l['gates'],checked_bindings=len(b),managed_actions=len(calls),selected_link_indices=selected,anchors=len(l['anchors']),scope_closed=True,producer_imports=False,external_peer_review=False,limits='Exact literal links/first-selection/arguments/time/hash/anchors/scope; manual documentation identity, not actual API response or original manuscript/rule certification')
    with (R/'results/LR135/v1/independent_audit.json').open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
    print(json.dumps(v))
if __name__=='__main__':main()
