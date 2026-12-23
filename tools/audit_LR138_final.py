"""LR138 separate record audit; producer never imported."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR138_reference import reference,reference_first
def read(p):return json.loads((R/p).read_text(encoding='utf8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def stamp(x):return datetime.fromisoformat(x.replace(' UTC','+00:00'))
def main():
    bindings={}
    for name in ['preregistration','code_freeze']:
        for p,h in read(f'data/metadata/LR138_{name}.json')['bindings'].items():assert sha(p)==h,p;bindings[p]=h
    reg=read('data/metadata/LR138_preregistration.json');q=read('results/LR138/v1/qualification.json');e=read('results/LR138/v1/evidence_freeze.json');l=read('literature/notes/LR138/call_and_selection_ledger.json')
    assert q['status']=='PASS' and q['no_network'] and e['scope_closed'] and e['ledger']==l
    for p,h in e['bindings'].items():assert sha(p)==h,p;bindings[p]=h
    for f in q['fixtures']:assert reference(f['candidate'])==f['producer']==f['independent'] and f['producer']['eligible']==f['expected']
    assert reference_first(q['selection']['candidates'])==q['selection']['expected']
    cs=l['candidates'];assert reference_first(cs)==l['selected_candidate_indices']
    saved=read('literature/notes/LR138/candidate_decisions.json');checked=read('results/LR138/v1/candidate_check.json')
    assert saved['candidates']==cs and saved['selected_candidate_indices']==l['selected_candidate_indices'] and checked['status']=='PASS'
    assert checked['candidate_decisions_sha256']==sha('literature/notes/LR138/candidate_decisions.json')
    last=-1
    for c in cs:
        assert reference(c)==c['decision'];s=read(c['source_note'])['result'];a=c['excerpt_start'];b=c['excerpt_end']
        assert a>=last and s[a:b]==c['excerpt'] and c['title'] in c['excerpt'] and c['url'] in c['excerpt'];last=b
    calls=l['calls'];assert 1<=len(calls)<=3 and calls[0]['kind']=='search' and calls[0]['args']==reg['search_arguments']
    assert [c['candidate_index'] for c in calls[1:]]==l['selected_candidate_indices']
    previous=stamp(read('data/metadata/LR138_code_freeze.json')['utc'])
    for i,c in enumerate(calls):
        intent=read(c['intent']);ret=read(c['return']);assert intent['args']==ret['args']==c['args'] and intent['kind']==c['kind']
        assert previous<stamp(intent['utc'])<=stamp(ret['utc'])<stamp(e['utc']);previous=stamp(ret['utc'])
        assert type(ret['result']) is str and ret['result']
        if i:
            assert c['kind']=='record' and c['args']==dict(open=[dict(ref_id=cs[c['candidate_index']]['url'])],response_length='long') and c['no_delivery_followed']
            assert stamp(checked['utc'])<stamp(intent['utc'])
        for a in c.get('metadata_anchors',[]):assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
    for a in l['anchors']:assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
    x=read('data/metadata/LR138_exposure_log.json');assert x['search_queries']==3 and x['managed_search_calls']==1 and x['record_opens']==len(calls)-1 and not x['pristine_claim']
    assert all(x[k]==0 for k in ['ordinary_GETs','clicks','finds','image_views','explicit_OCR','protected_body_reads','new_native_images','rule_argument_adoption'])
    assert l['prior_Archive_edition_lookup_closed'] and l['no_witness_merge'] and l['no_author_language_key_claim']
    for tag in ['registration','qualification','code_freeze','search_prepare','candidate_check','evidence_freeze']:
        g=read(f'logs/storage_resume_2026_10_03/LR138_{tag}_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_SCOPED_METADATA_RECORDS',P0='PASS_SCOPED_PROVENANCE',gates=l['gates'],checked_bindings=len(bindings),candidates=len(cs),selected=l['selected_candidate_indices'],managed_calls=len(calls),anchors=len(l['anchors']),source_exposure=x['actual_managed_return_exposure'],scope_closed=True,producer_imports=False,external_peer_review=False,limits='Same-agent separate literal selection/hash/argument/time/anchor checks; not human reading certification, historical truth or complete encoder')
    with (R/'results/LR138/v1/independent_audit.json').open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
    print(json.dumps(v))
if __name__=='__main__':main()
