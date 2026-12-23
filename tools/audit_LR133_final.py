"""Independent source-string and scoped record audit; producer never imported."""
from pathlib import Path
from urllib.parse import urlparse
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
def reference(c):
    parsed=urlparse(c['url']);host=(parsed.hostname or '').lower();domain=None
    if parsed.scheme in ['http','https'] and parsed.username is None and parsed.password is None:
        for root in ['jstor.org','archive.org','books.google.com','digizeitschriften.de']:
            a=host.split('.');b=root.split('.')
            if len(a)>=len(b) and a[-len(b):]==b:domain=root;break
    title=c['title'].casefold();text=c['excerpt'].casefold();year=False
    for i in range(max(0,len(text)-3)):
        if text[i:i+4]=='1874' and (i==0 or not text[i-1].isdigit()) and (i+4==len(text) or not text[i+4].isdigit()):year=True
    if domain is None:s='INELIGIBLE_PLATFORM'
    elif title.find('ars notaria')>=0 and text.find('rose')>=0 and text.find('hermes')>=0 and year:s='ROSE_ARTICLE_LEAD_ONLY'
    elif title.find('hermes')>=0 and year:s='JOURNAL_1874_LEAD_VOLUME_UNKNOWN'
    else:s='INELIGIBLE_TITLE_OR_FIELDS'
    return dict(domain=domain,status=s,eligible=s in ['ROSE_ARTICLE_LEAD_ONLY','JOURNAL_1874_LEAD_VOLUME_UNKNOWN'])
def reference_first(candidates):
    indices=[]
    for i,c in enumerate(candidates):
        v=reference(c)
        if v['eligible'] and all(reference(candidates[j])['domain']!=v['domain'] for j in indices):indices.append(i)
    return indices
def read(p):return json.loads((R/p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def stamp(s):return datetime.fromisoformat(s.replace(' UTC','+00:00'))
def main():
    b={}
    for n in ['preregistration','code_freeze']:
        for p,h in read(f'data/metadata/LR133_{n}.json')['bindings'].items():assert sha(p)==h,p;b[p]=h
    reg=read('data/metadata/LR133_preregistration.json');q=read('results/LR133/v1/qualification.json');e=read('results/LR133/v1/evidence_freeze.json');l=read('literature/notes/LR133/call_and_selection_ledger.json')
    assert e['scope_closed'] and l==e['selection'] and q['status']=='PASS'
    for p,h in e['bindings'].items():assert sha(p)==h,p;b[p]=h
    a=reg['lead'];assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
    assert len(q['identity_fixtures'])==20 and q['invalid_plans']==6
    for f in q['identity_fixtures']:assert reference(f['candidate'])==f['producer']==f['independent'] and f['expected']==f['producer']['status']
    assert reference_first(q['selection']['candidates'])==q['selection']['expected']
    cs=l['candidates'];assert reference_first(cs)==l['selected_candidate_indices']
    end=-1
    for c in cs:
        assert reference(c)==c['decision'];s=read(c['source_note'])['result']
        assert s[c['excerpt_start']:c['excerpt_end']]==c['excerpt'] and c['title'] in c['excerpt'] and c['url'] in c['excerpt'] and c['excerpt_start']>=end;end=c['excerpt_end']
    calls=l['calls'];assert 1<=len(calls)<=5 and calls[0]['kind']=='search' and calls[0]['args']==reg['search_arguments']
    assert [c['candidate_index'] for c in calls[1:]]==l['selected_candidate_indices']
    previous=stamp(read('data/metadata/LR133_code_freeze.json')['utc']);seen=set()
    for i,c in enumerate(calls):
        intent=read(c['intent']);ret=read(c['return']);assert c['args']==intent['args']==ret['args'] and intent['kind']==c['kind']
        assert previous<stamp(intent['utc'])<=stamp(ret['utc'])<stamp(e['utc']);previous=stamp(ret['utc'])
        assert isinstance(ret['result'],str) and ret['result']
        if i:
            assert c['kind']=='record' and set(c['args'])=={'open','response_length'} and len(c['args']['open'])==1 and set(c['args']['open'][0])=={'ref_id'}
            candidate=cs[c['candidate_index']];assert c['args']['open'][0]['ref_id']==candidate['url'] and candidate['decision']['domain'] not in seen;seen.add(candidate['decision']['domain'])
            assert c['no_delivery_followed']
        for a in c.get('metadata_anchors',[]):assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
    for a in l['anchors']:assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
    assert l['no_source_bytes_admitted'] and l['no_rule_argument_evaluation'] and l['partial_edition_separate_from_Mentz'] and l['no_Tilbury_attribution_promoted']
    x=read('data/metadata/LR133_exposure_log.json');assert x['search_queries']==4 and x['managed_search_calls']==1 and x['record_opens']==len(calls)-1 and not x['pristine_claim']
    assert all(x[k]==0 for k in ['clicks','followup_opens','ordinary_GETs','image_views','explicit_OCR','protected_body_reads','new_native_images','rule_argument_evaluation'])
    for tag in ['registration','qualification','code_freeze','search_prepare','evidence_freeze']:
        g=read(f'logs/storage_resume_2026_10_03/LR133_{tag}_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS_SCOPED_RECORD_PROVENANCE',gates=l['gates'],checked_bindings=len(b),candidates=len(cs),selected=l['selected_candidate_indices'],managed_calls=len(calls),anchors=len(l['anchors']),scope_closed=True,producer_imports=False,external_peer_review=False,limits='Literal first-selection/arguments/order/budgets/hash/anchor/exposure checks; same-agent metadata source roles, no original rules, historical attribution or completeness certification.')
    with (R/'results/LR133/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
    print(json.dumps(v))
if __name__=='__main__':main()
