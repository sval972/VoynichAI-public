from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
def reference_role(label):
    text=' '.join(label.lower().split())
    if ((text.find('search')>=0 or text.find('scrap')>=0) and (text.find('api')>=0 or text.find('documentation')>=0)) or text.find('advanced search')>=0:return 'search_doc'
    if text.find('microservice')>=0 and (text.find('rest')>=0 or text.find('overview')>=0):return 'microservice_overview'
    if text.find('query syntax')>=0 or text in ('parameters','query parameters'):return 'syntax_doc'
    return None
def reference_link(parent,stage):
    if parent['identity_admitted'] is not True or parent['query_syntax_complete'] is True:return None
    options=[i for i,l in enumerate(parent['links']) if l['documentation_link'] and not l['data_request'] and reference_role(l['label']) in (('search_doc',) if stage==1 else ('search_doc','syntax_doc'))]
    if not options and stage==1:options=[i for i,l in enumerate(parent['links']) if l['documentation_link'] and not l['data_request'] and reference_role(l['label'])=='microservice_overview']
    return min(options) if options else None
def read(p):return json.loads((R/p).read_text(encoding='utf8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def stamp(s):return datetime.fromisoformat(s.replace(' UTC','+00:00'))
def main():
    b={}
    for n in ['preregistration','code_freeze']:
        for p,h in read(f'data/metadata/LR136_{n}.json')['bindings'].items():assert sha(p)==h,p;b[p]=h
    reg=read('data/metadata/LR136_preregistration.json');q=read('results/LR136/v1/qualification.json');e=read('results/LR136/v1/evidence_freeze.json');l=read('literature/notes/LR136/call_and_selection_ledger.json');assert e['scope_closed'] and l==e['selection']
    for p,h in e['bindings'].items():assert sha(p)==h,p;b[p]=h
    assert q['status']=='PASS' and len(q['label_fixtures'])==10 and q['invalid_plans']==6
    for f in q['label_fixtures']:assert reference_role(f['label'])==f['expected']==f['producer']==f['independent']
    for f in q['branch_fixtures']:assert reference_link(f['parent'],f['stage'])==f['expected']
    a=reg['lead'];assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
    calls=l['calls'];assert 1<=len(calls)<=3 and calls[0]['kind']=='index' and calls[0]['args']==reg['initial_arguments']
    previous=stamp(read('data/metadata/LR136_code_freeze.json')['utc'])
    for i,c in enumerate(calls):
        intent=read(c['intent']);ret=read(c['return']);assert c['kind']==intent['kind'] and c['args']==intent['args']==ret['args'] and previous<stamp(intent['utc'])<=stamp(ret['utc'])<stamp(e['utc']);previous=stamp(ret['utc'])
        if i:
            parent=calls[i-1];j=reference_link(parent,i);assert j is not None and c['kind']=='documentation_child' and c['parent_call_index']==i-1 and c['link_index']==j and c['args']==parent['links'][j]['args']
            assert set(c['args']) in [{'open','response_length'},{'click','response_length'}]
        last=-1
        for link in c['links']:
            for a in link['anchors']:assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
            assert link['anchors'][0]['start']>=last and link['label'] in link['anchors'][0]['literal'];last=link['anchors'][0]['start']
    if len(calls)<3:assert reference_link(calls[-1],len(calls)) is None
    for a in l['anchors']:assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
    assert l['documentation_only'] and l['actual_catalogue_queries']==0 and l['no_original_work_or_rules_admitted']
    x=read('data/metadata/LR136_exposure_log.json');assert x['managed_actions']==len(calls) and not x['pristine_claim'] and all(x[k]==0 for k in ['search_queries','API_queries','ordinary_GETs','image_views','explicit_OCR','protected_body_reads','new_native_images'])
    for tag in ['registration','qualification','code_freeze','index_prepare','evidence_freeze']:
        g=read(f'logs/storage_resume_2026_10_03/LR136_{tag}_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS_SCOPED_DOCUMENT_RECORD_PROVENANCE',gates=l['gates'],checked_bindings=len(b),managed_actions=len(calls),anchors=len(l['anchors']),scope_closed=True,producer_imports=False,external_peer_review=False,limits='Exact source/firstlink/branch/arguments/order/budget/hash/anchor checks; documentation roles manually assessed, not live API qualification or historical source/rule certification')
    with (R/'results/LR136/v1/independent_audit.json').open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
    print(json.dumps(v))
if __name__=='__main__':main()
